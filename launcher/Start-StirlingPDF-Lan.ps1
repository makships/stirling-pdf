# Start Stirling PDF on this PC and open it at the PC's LAN IP.
# Run from PowerShell:
#   powershell -ExecutionPolicy Bypass -File .\Start-StirlingPDF-Lan.ps1

$ErrorActionPreference = "Stop"
$Port = 18766
$Name = "stirling-pdf-local"
$Image = "docker.stirlingpdf.com/stirlingtools/stirling-pdf:3.6.2"

$cfg = Get-NetIPConfiguration | Where-Object {
  $_.NetAdapter.Status -eq "Up" -and $null -ne $_.IPv4DefaultGateway -and $null -ne $_.IPv4Address
} | Select-Object -First 1

if (-not $cfg) {
  throw "No active IPv4 address with a default gateway was found."
}

$ip = $cfg.IPv4Address.IPAddress
Write-Host "Using this PC's IP address: $ip"

docker --context desktop-linux rm -f $Name | Out-Null
docker --context desktop-linux run -d `
  --name $Name `
  -p "${ip}:${Port}:8080" `
  --memory 4g `
  --restart unless-stopped `
  -e SECURITY_ENABLELOGIN=false `
  -e SYSTEM_DEFAULTLOCALE=en-US `
  -v stirling-pdf-local-config:/configs `
  -v stirling-pdf-local-storage:/storage `
  $Image

$healthy = $false
for ($i = 0; $i -lt 60; $i++) {
  $health = docker --context desktop-linux inspect $Name --format "{{.State.Health.Status}}"
  if ($health -eq "healthy") {
    $healthy = $true
    break
  }
  Start-Sleep -Seconds 2
}

if (-not $healthy) {
  throw "Stirling PDF did not become healthy. Check Docker Desktop, container $Name."
}

$url = "http://${ip}:${Port}/"
Start-Process $url
Write-Host "Opened $url"
