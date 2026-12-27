# Stirling PDF — Architecture

System-level architecture: data flow, components, invariants, and threat model. Updated only when the architecture materially changes.

For the story of why the Windows path uses the PC address, see [`PROJECT-BRIEF.md`](PROJECT-BRIEF.md). For agent-facing notes, see [`../CLAUDE.md`](../CLAUDE.md).

---

## Data flow

The Windows path is the one that opens from a PC browser. The Linux Compose path is the second way to run the same app.

```
Windows PC
  Stirling PDF.pyw
       │  starts Docker Desktop if the engine is down
       │  reads the PC IPv4 that has a default gateway
       ▼
  Docker Desktop (context desktop-linux)
       │  pulls docker.stirlingpdf.com/stirlingtools/stirling-pdf:3.6.2
       ▼
  container stirling-pdf-local
       │  published as <pc-ip>:18766 → container port 8080
       │  SECURITY_ENABLELOGIN=false
       │  memory limit 4g
       ├── volume stirling-pdf-local-config  → /configs
       └── volume stirling-pdf-local-storage → /storage
       │
       ▼
  browser opens http://<pc-ip>:18766/

Linux host
  scripts/start.sh
       ├── Portainer CE on ports 19000 and 19443
       └── Compose service stirling-pdf on port 8080
              image docker.stirlingpdf.com/stirlingtools/stirling-pdf:latest
              bind mounts under stirling-data/
```

## Components

| Component | Responsibility | Reads from | Writes to |
|---|---|---|---|
| `launcher/Stirling PDF.pyw` | Clickable app: starts Docker Desktop if needed, publishes Stirling on the current PC address, opens the browser | Windows network config, Docker Desktop | container `stirling-pdf-local`, the default browser |
| `launcher/stirling_launch.py` | Launch steps used by the desktop app | Docker inspect output | container `stirling-pdf-local` |
| `launcher/Install-StirlingPDF-Shortcut.ps1` | Creates the Desktop shortcut **Stirling PDF** with the Stirling PDF logo | `pythonw.exe`, the `.pyw` launcher, `stirling-pdf.ico` | Desktop shortcut |
| `launcher/Start-StirlingPDF-Lan.ps1` | Finds the PC IPv4, recreates the local container, waits for healthy, opens the browser | Windows network config, Docker Desktop | container `stirling-pdf-local` |
| `launcher/Launch-StirlingPDF.ps1` | Opens `http://localhost:8080` when that address already answers | localhost port 8080 | the default browser |
| `launcher/Launch-StirlingPDF.cmd` | Starts the PowerShell opener above | the `.ps1` beside it | same as the opener |
| Docker Desktop | Runs the Linux container and publishes port 18766 on the PC address | the Stirling image | the running container |
| `stirling-pdf-local` | Serves the PDF tools | `/configs`, `/storage` | the same volumes |
| `scripts/start.sh` | Starts Docker if needed, then Portainer, then the Compose service | `.secrets/`, Compose files | Portainer public URL, running containers |
| `docker-compose.yml` | Defines the Linux Stirling service | `stirling-data/` | `stirling-data/` |
| `portainer-compose.yml` | Defines Portainer and mounts the Docker socket | `.secrets/portainer_admin_password.txt` | volume `portainer_data` |

## Storage layers

| Layer | Authoritative? | Where | Invariant |
|---|---|---|---|
| Windows config volume | Yes, for the PC instance | Docker volume `stirling-pdf-local-config` | Survives container recreate. The start script removes the container and keeps the volume |
| Windows storage volume | Yes, for the PC instance | Docker volume `stirling-pdf-local-storage` | Same as the config volume |
| Linux bind mounts | Yes, for the Compose instance | `stirling-data/configs`, `logs`, `customFiles`, `pipeline`, `storage`, `tessdata` | Gitignored. Back up `configs` before a major image upgrade |
| Portainer data | Yes, for the Docker GUI | volume `portainer_data` | Separate from Stirling files |
| Portainer password | Yes, for that host only | `.secrets/portainer_admin_password.txt` | Created by `scripts/start.sh`. Mode 600. Never committed |
| PC IPv4 address | No | Read at start from Windows | Changes with the network. The start script publishes whatever address it finds |

The Windows volumes and the Linux `stirling-data/` folders are separate stores. Starting one path does not copy files into the other.

## External dependencies

| System | Purpose | Auth | Failure mode |
|---|---|---|---|
| Stirling PDF image registry | Supplies the application image | None for the public image | Pull fails and the container does not start |
| Docker Desktop | Runs the Windows container | Local Docker Desktop | Script stops if the `desktop-linux` context cannot start the container |
| Docker Engine | Runs the Linux Compose path | Local socket | `scripts/start.sh` exits if Docker does not become ready |
| Portainer CE image | Docker GUI on the Linux host | Admin password file on that host | GUI stays down; Stirling can still run from Compose |

## Threat model

- **A password in git:** Portainer's password file and any Stirling login secret stay in `.secrets/` or outside the repo. `.gitignore` excludes `.secrets/`, `stirling-data/`, and `.env`.
- **The PC address in a public repo:** the start script reads the address at run time. Docs use `<this-pc-ip>` and never a real address.
- **Login off on a published port:** the Windows container is published on the PC's LAN address, and the Linux service is published on port 8080, with `SECURITY_ENABLELOGIN=false`. Anyone who can reach that address and port can use the tools. Keep the port on a network you trust.
- **Docker socket in Portainer:** Portainer mounts `/var/run/docker.sock`. Access to Portainer is access to Docker on that host. The password file is the control.
- **PDF files left in volumes:** uploaded and saved files stay in the named volumes or `stirling-data/`. Removing the container does not delete them. Delete the volume or folder when the files should go.

## Invariants

- The Windows start path publishes the container on the PC IPv4 address and port 18766. The desktop app reads that address each time it runs.
- Login stays off for both paths in this repo, so opening the URL loads the tools.
- The Windows image tag is pinned to `3.6.2`. The Compose file uses `latest`.
- Secrets, runtime PDF data, and the generated Portainer stack file stay out of git.
- The repo does not record a real PC address.
