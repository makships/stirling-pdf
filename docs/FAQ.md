# FAQ — Query Cookbook

Recipes for the usual questions about this setup. Each entry is the question, then the command.

---

## Windows

### How do I start Stirling PDF on this PC?

Create the Desktop shortcut once:

```powershell
powershell -ExecutionPolicy Bypass -File .\launcher\Install-StirlingPDF-Shortcut.ps1
```

Then double-click **Stirling PDF**. The shortcut uses the Stirling PDF logo. The app starts Docker Desktop if needed, publishes Stirling on this PC's current address, and opens the browser.

If the shortcut still shows the Python icon, run the installer again.

### Why did the bookmark stop opening Stirling PDF?

The bookmark stores one address, such as `http://<this-pc-ip>:18766/`. It works only while Docker Desktop is running and the container is still published on that same address. Open the Desktop app instead. It looks up the current address each time.

### How do I open the page again after it is already running?

Double-click **Stirling PDF**. If the container is already healthy on the current address, the app opens the browser and leaves the container running.

### How do I check that the container is healthy?

```powershell
docker --context desktop-linux inspect stirling-pdf-local --format "{{.State.Health.Status}}"
```

Healthy prints `healthy`.

### How do I start the container after a stop, without recreating it?

```powershell
docker --context desktop-linux start stirling-pdf-local
```

Use the start script again when the PC address has changed. A plain start keeps the address that was published last time.

### How do I read the container logs?

```powershell
docker --context desktop-linux logs --tail 100 stirling-pdf-local
```

### How do I stop it?

```powershell
docker --context desktop-linux stop stirling-pdf-local
```

Settings and files stay in the named volumes `stirling-pdf-local-config` and `stirling-pdf-local-storage`.

### Where is this PC's address?

```powershell
Get-NetIPConfiguration | Where-Object { $_.NetAdapter.Status -eq "Up" -and $null -ne $_.IPv4DefaultGateway -and $null -ne $_.IPv4Address } | Select-Object -First 1 -ExpandProperty IPv4Address
```

The start script uses the same rule.

---

## Linux host

### How do I start Docker, Portainer, and Stirling PDF together?

```bash
./scripts/start.sh
```

Stirling PDF is then at `http://127.0.0.1:8080`. Portainer is at `http://127.0.0.1:19000`.

### How do I start only Stirling PDF?

```bash
docker compose up -d
```

### How do I update the Compose image?

```bash
docker compose pull
docker compose up -d
```

Files stay in `stirling-data/`.

### Where is the Portainer password?

On the host that ran `scripts/start.sh`, in `.secrets/portainer_admin_password.txt`. The user is `admin`.

---

## Diagram

### How do I redraw the architecture picture?

```bash
node docs/design/architecture/render.mjs docs/design/architecture/architecture.layout.mjs --out docs --name architecture
```

Add `--check` to confirm the committed SVG still matches the layout.

---

## Adding to this FAQ

When the same command comes up twice, add it here with the flags that actually worked.
