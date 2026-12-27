# Stirling PDF

![Stirling PDF](launcher/stirling-pdf.png)

Self-hosted [Stirling PDF](https://docs.stirlingpdf.com/): merge, split, compress, convert, OCR, sign, and other PDF tools in the browser. This repo starts that app with Docker.

On Windows, the working path publishes Stirling PDF on this PC's IPv4 address. The script reads the address when it runs. The address is not stored in the repo.

Official install notes: [Install with Docker](https://docs.stirlingpdf.com/Server/Install/Docker/).

## Architecture

![Architecture](docs/architecture.png)

On Windows, the Stirling PDF app starts Docker Desktop if needed, starts `stirling-pdf-local`, publishes it on this PC's current address at port 18766, and opens the browser. Settings and files stay in named Docker volumes. A Linux host can also run the Compose files: Stirling PDF on port 8080, and Portainer on port 19000.

The formal write-up is [`docs/architecture.md`](docs/architecture.md). Re-render the picture with `node docs/design/architecture/render.mjs docs/design/architecture/architecture.layout.mjs --out docs --name architecture`. Add `--check` to verify that `docs/architecture.svg` matches the layout.

## Windows: open Stirling PDF

A browser bookmark stores one fixed address. That page opens only while Docker Desktop is running and the container is still published on that same address. If the PC gets a new address, or Docker is closed, the bookmark stops working.

Use the Stirling PDF app instead. One click starts Docker Desktop in the background, publishes Stirling on this PC's current address, and opens the browser.

1. Install Python if `pythonw` is not already on the PC.
2. From the repo folder, create the Desktop shortcut:

```powershell
powershell -ExecutionPolicy Bypass -File .\launcher\Install-StirlingPDF-Shortcut.ps1
```

3. Double-click **Stirling PDF** on the Desktop. The shortcut uses the [Stirling PDF logo](https://dashboardicons.com/icons/stirling-pdf).

The app uses `docker.stirlingpdf.com/stirlingtools/stirling-pdf:3.6.2`, waits until the page answers, and opens `http://<this-pc-ip>:18766/`. Login is off. The page opens on the tools.

If the Desktop shortcut still shows the Python icon, run the installer again.

You can also double-click `launcher\Stirling PDF.pyw`.

The older PowerShell start script is still in `launcher\Start-StirlingPDF-Lan.ps1`.

```powershell
Start-Process "https://github.com/makships/stirling-pdf"
```

## Linux host: Compose and Portainer

`scripts/start.sh` starts Docker if needed, then Portainer, then Stirling PDF.

```bash
./scripts/start.sh
```

| App | Address on that host |
| --- | --- |
| Stirling PDF | http://localhost:8080 |
| Portainer | http://localhost:19000 |

Portainer login is user `admin`. The password is created on that host in `.secrets/portainer_admin_password.txt`. That file stays out of git.

To start only Stirling PDF:

```bash
docker compose up -d
```

Settings and files for this path live in `stirling-data/`. That folder stays out of git.

## Layout

```
stirling-pdf/
├── launcher/     Stirling PDF desktop app, shortcut installer, and start scripts
├── tests/        Launcher tests
├── scripts/      Linux start script for Docker, Portainer, and Stirling PDF
├── docs/         Architecture, FAQ, and the diagram sources
├── docker-compose.yml
├── portainer-compose.yml
├── CLAUDE.md     Agent-facing notes
├── LICENSE       MIT
└── README.md
```

## Docs

- [`docs/architecture.md`](docs/architecture.md) — components, storage, and the threat model
- [`docs/FAQ.md`](docs/FAQ.md) — commands for start, stop, health, and logs
- [`docs/PROJECT-BRIEF.md`](docs/PROJECT-BRIEF.md) — why the Windows path uses the PC address

## License

MIT — see [`LICENSE`](LICENSE). Stirling PDF itself is a separate project; this repo only holds the Docker setup around it.

The Desktop shortcut icon is the Stirling PDF logo from [Dashboard Icons](https://dashboardicons.com/icons/stirling-pdf), used under the Apache License 2.0.
