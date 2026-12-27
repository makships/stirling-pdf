"""Start Stirling PDF on this PC and open it in the browser.

Double-click launcher/Stirling PDF.pyw, or run:
    python launcher/stirling_launch.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

PORT = 18766
CONTAINER = "stirling-pdf-local"
IMAGE = "docker.stirlingpdf.com/stirlingtools/stirling-pdf:3.6.2"
DOCKER_CONTEXT = "desktop-linux"
CONFIG_VOLUME = "stirling-pdf-local-config"
STORAGE_VOLUME = "stirling-pdf-local-storage"


class LaunchError(Exception):
    """A launch step failed and the page should not be opened."""


def page_url(ip: str, port: int = PORT) -> str:
    return f"http://{ip}:{port}/"


def choose_ipv4(adapters: list[dict]) -> str:
    for adapter in adapters:
        if adapter.get("up") and adapter.get("gateway") and adapter.get("address"):
            return str(adapter["address"])
    raise LaunchError("No active IPv4 address with a default gateway was found.")


def binding_matches(host_ip: str, host_port: str, current_ip: str, port: int = PORT) -> bool:
    return host_ip == current_ip and str(host_port) == str(port)


def should_reuse(
    *,
    running: bool,
    health: str,
    host_ip: str,
    host_port: str,
    current_ip: str,
    port: int = PORT,
) -> bool:
    return bool(running) and health == "healthy" and binding_matches(host_ip, host_port, current_ip, port)


def launch(runtime) -> str:
    if not runtime.docker_ready():
        runtime.start_docker_desktop()
        runtime.wait_for_docker()
    ip = runtime.current_ip()
    info = runtime.inspect()
    if not (
        info
        and should_reuse(
            running=info.get("running", False),
            health=info.get("health", ""),
            host_ip=info.get("host_ip", ""),
            host_port=info.get("host_port", ""),
            current_ip=ip,
        )
    ):
        runtime.recreate(ip)
    runtime.wait_until_ready(ip)
    url = page_url(ip)
    runtime.open_browser(url)
    return url


def _run(args: list[str], timeout: int = 60) -> subprocess.CompletedProcess:
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)


def docker_desktop_candidates() -> list[Path]:
    roots = [
        os.environ.get("ProgramFiles", r"C:\Program Files"),
        os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
        os.environ.get("LOCALAPPDATA", ""),
    ]
    names = [
        Path("Docker") / "Docker" / "Docker Desktop.exe",
        Path("Docker") / "Docker Desktop.exe",
    ]
    found = []
    for root in roots:
        if not root:
            continue
        for name in names:
            path = Path(root) / name
            if path.is_file():
                found.append(path)
    return found


class WindowsRuntime:
    def current_ip(self) -> str:
        script = (
            "Get-NetIPConfiguration | Where-Object { "
            "$_.NetAdapter.Status -eq 'Up' -and $null -ne $_.IPv4DefaultGateway -and $null -ne $_.IPv4Address "
            "} | Select-Object -First 1 | ForEach-Object { $_.IPv4Address.IPAddress }"
        )
        result = _run(["powershell", "-NoProfile", "-Command", script], timeout=30)
        ip = (result.stdout or "").strip().splitlines()
        if result.returncode != 0 or not ip:
            raise LaunchError("No active IPv4 address with a default gateway was found.")
        return ip[0].strip()

    def docker_ready(self) -> bool:
        result = _run(["docker", "--context", DOCKER_CONTEXT, "info"], timeout=20)
        return result.returncode == 0

    def start_docker_desktop(self) -> None:
        candidates = docker_desktop_candidates()
        if not candidates:
            raise LaunchError("Docker Desktop was not found. Install it, then open Stirling PDF again.")
        subprocess.Popen([str(candidates[0])], close_fds=True)

    def wait_for_docker(self, attempts: int = 60) -> None:
        for _ in range(attempts):
            if self.docker_ready():
                return
            time.sleep(2)
        raise LaunchError("Docker Desktop did not start. Open Docker Desktop, then try again.")

    def inspect(self) -> dict | None:
        result = _run(
            ["docker", "--context", DOCKER_CONTEXT, "inspect", CONTAINER, "--format", "{{json .}}"],
            timeout=30,
        )
        if result.returncode != 0 or not result.stdout.strip():
            return None
        data = json.loads(result.stdout)
        state = data.get("State") or {}
        health = ((state.get("Health") or {}).get("Status")) or ""
        bindings = ((data.get("HostConfig") or {}).get("PortBindings") or {}).get("8080/tcp") or []
        binding = bindings[0] if bindings else {}
        return {
            "running": bool(state.get("Running")),
            "health": health,
            "host_ip": binding.get("HostIp") or "",
            "host_port": binding.get("HostPort") or "",
        }

    def recreate(self, ip: str) -> None:
        _run(["docker", "--context", DOCKER_CONTEXT, "rm", "-f", CONTAINER], timeout=60)
        result = _run(
            [
                "docker",
                "--context",
                DOCKER_CONTEXT,
                "run",
                "-d",
                "--name",
                CONTAINER,
                "-p",
                f"{ip}:{PORT}:8080",
                "--memory",
                "4g",
                "--restart",
                "unless-stopped",
                "-e",
                "SECURITY_ENABLELOGIN=false",
                "-e",
                "SYSTEM_DEFAULTLOCALE=en-US",
                "-v",
                f"{CONFIG_VOLUME}:/configs",
                "-v",
                f"{STORAGE_VOLUME}:/storage",
                IMAGE,
            ],
            timeout=180,
        )
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "docker run failed").strip()
            raise LaunchError(detail)

    def wait_until_ready(self, ip: str, attempts: int = 60) -> None:
        url = page_url(ip)
        for _ in range(attempts):
            info = self.inspect()
            if info and info.get("health") == "healthy" and _page_answers(url):
                return
            time.sleep(2)
        raise LaunchError("Stirling PDF did not become ready. Check Docker Desktop.")

    def open_browser(self, url: str) -> None:
        webbrowser.open(url)


def _page_answers(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=3) as response:
            return 200 <= response.status < 500
    except (urllib.error.URLError, TimeoutError, ValueError):
        return False


def _show_error(message: str) -> None:
    try:
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Stirling PDF", message)
        root.destroy()
    except Exception:
        print(message, file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    del argv
    try:
        launch(WindowsRuntime())
    except LaunchError as exc:
        _show_error(str(exc))
        return 1
    except Exception as exc:
        _show_error(str(exc))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
