# Stirling PDF

Self-hosted [Stirling PDF](https://docs.stirlingpdf.com/): merge, split, compress, convert, OCR, sign, and other PDF tools in the browser. This repo starts that app with Docker.

On Windows, the working path publishes Stirling PDF on this PC's IPv4 address. The script reads the address when it runs. The address is not stored in the repo.

Official install notes: [Install with Docker](https://docs.stirlingpdf.com/Server/Install/Docker/).

## Architecture

![Architecture](docs/architecture.png)

On Windows, a PowerShell script starts `stirling-pdf-local` in Docker Desktop, publishes it on this PC's address at port 18766, and opens the browser. Settings and files stay in named Docker volumes. A Linux host can also run the Compose files: Stirling PDF on port 8080, and Portainer on port 19000.

The formal write-up is [`docs/architecture.md`](docs/architecture.md). Re-render the picture with `node docs/design/architecture/render.mjs docs/design/architecture/architecture.layout.mjs --out docs --name architecture`. Add `--check` to verify that `docs/architecture.svg` matches the layout.

## Windows: start Stirling on this PC

1. Start Docker Desktop and leave it on **Linux containers**.
2. From the repo folder, run the start script:

```powershell
powershell -ExecutionPolicy Bypass -File .\launcher\Start-StirlingPDF-Lan.ps1
```

The script finds this PC's IPv4 address, recreates `stirling-pdf-local` from `docker.stirlingpdf.com/stirlingtools/stirling-pdf:3.6.2`, waits until Docker reports healthy, and opens `http://<this-pc-ip>:18766/`.

3. In Docker Desktop, **Containers**, `stirling-pdf-local` should show **Healthy**.

Login is off. The page opens on the tools.

If the container is stopped, start it again from Docker Desktop, or run:

```powershell
docker --context desktop-linux start stirling-pdf-local
```

If this PC's address changes, run the start script again so the published address matches.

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
├── launcher/     Windows start script and the older localhost opener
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
