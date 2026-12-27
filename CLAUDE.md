---
mode: LEAN
audience: SELF
---

# Stirling PDF

Docker setup for a self-hosted Stirling PDF instance. The Windows start path publishes the container on this PC's IPv4 address.

## Tech stack

- Stirling PDF image `docker.stirlingpdf.com/stirlingtools/stirling-pdf:3.6.2` on Windows
- The same image family, tag `latest`, in `docker-compose.yml`
- Docker Desktop on Windows, context `desktop-linux`
- Portainer CE on the Linux Compose path
- Python desktop launcher, PowerShell start script, Bash start script

## Folder structure

- `launcher/` — Windows desktop app, Stirling PDF logo, shortcut installer, and start scripts
- `tests/` — launcher tests
- `scripts/start.sh` — Linux start for Docker, Portainer, and Stirling PDF
- `docs/` — architecture, FAQ, project brief, diagram sources
- `docker-compose.yml` — Stirling PDF on port 8080
- `portainer-compose.yml` — Portainer on ports 19000 and 19443

## Architectural invariants

- Windows publish address is the PC IPv4, port 18766. The desktop app reads the address at run time.
- Login stays off (`SECURITY_ENABLELOGIN=false`).
- Do not commit `.secrets/`, `stirling-data/`, `.env`, or a real PC address.
- Windows volumes `stirling-pdf-local-config` and `stirling-pdf-local-storage` are separate from Linux `stirling-data/`.

## Security rules

- No passwords in tracked files.
- Portainer's password is created on the host in `.secrets/portainer_admin_password.txt`.
- A published port with login off is reachable by anyone who can open that address. Document that; do not add a real address to the docs.

## Status pointers

- Human overview: [`README.md`](README.md)
- Architecture: [`docs/architecture.md`](docs/architecture.md)
- Commands: [`docs/FAQ.md`](docs/FAQ.md)
- Why the PC address: [`docs/PROJECT-BRIEF.md`](docs/PROJECT-BRIEF.md)
- Diagram: [`docs/architecture.png`](docs/architecture.png)
