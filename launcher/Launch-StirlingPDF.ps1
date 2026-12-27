# Open Stirling PDF in the browser.
# Run from PowerShell:
#   powershell -ExecutionPolicy Bypass -File .\Launch-StirlingPDF.ps1

$ErrorActionPreference = "Stop"
$LaunchUrl = "http://localhost:8080"

try {
  $probe = Invoke-WebRequest -Uri $LaunchUrl -UseBasicParsing -TimeoutSec 5
  if ($probe.StatusCode -lt 200 -or $probe.StatusCode -ge 500) {
    throw "Stirling PDF returned HTTP $($probe.StatusCode)."
  }
} catch {
  Write-Host "Stirling PDF is not reachable at http://localhost:8080."
  Write-Host "Forward port 8080 from the cloud agent, then run this launcher again."
  exit 1
}

Start-Process $LaunchUrl
Write-Host "Opened $LaunchUrl"
