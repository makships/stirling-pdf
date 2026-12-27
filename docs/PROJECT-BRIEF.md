# Stirling PDF — Project Brief

Why this setup exists, what changed while getting it to open, and what it looks like now.

## Why this was needed

Stirling PDF is a browser toolbox for PDF files. The goal was a private copy that runs in Docker and can be opened from a Windows PC, including from the Docker UI.

The official image listens on port 8080 inside the container. On this PC, opening `localhost` did not reach that container. Publishing the same container on the PC's own IPv4 address did. The start script now does that publish step and opens the page.

## What changed

1. The first setup ran Stirling PDF and Portainer with Docker and Compose.
2. A sign-in launcher sat in front of the app. It hung, and the editor stayed on a loading screen.
3. The launcher was removed. Login was turned off, and Stirling was served directly.
4. `localhost` still did not open from the PC browser.
5. The container was published on the PC IPv4 address, port 18766. That page opened, and the tools loaded.

## What it looks like today

The Desktop app **Stirling PDF** is the Windows start path. It starts Docker Desktop if needed, publishes `stirling-pdf-local` on the current PC address, and opens `http://<this-pc-ip>:18766/`. A bookmark cannot do that, because it stores one fixed address.

The repo also keeps the Linux Compose files, the Portainer stack, and `scripts/start.sh`. Those are the host path. They are separate from the Windows volumes.

## Decisions that stayed

- Login stays off, so the page opens on the tools.
- The Windows image is pinned to `3.6.2`.
- The PC address is discovered at start. It is not written into the repo.
- Passwords and PDF working files stay out of git.

## Where to read next

- [`../README.md`](../README.md) — how to start it
- [`architecture.md`](architecture.md) — components and storage
- [`FAQ.md`](FAQ.md) — commands
