# Create a Desktop shortcut named "Stirling PDF".
# Run from the repo folder:
#   powershell -ExecutionPolicy Bypass -File .\launcher\Install-StirlingPDF-Shortcut.ps1

$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent $PSScriptRoot
$Launcher = Join-Path $PSScriptRoot "Stirling PDF.pyw"
$Icon = Join-Path $PSScriptRoot "stirling-pdf.ico"

$pythonw = Get-Command pythonw -ErrorAction SilentlyContinue
if (-not $pythonw) {
  $python = Get-Command python -ErrorAction SilentlyContinue
  if (-not $python) {
    throw "Python was not found. Install Python, then run this script again."
  }
  $pythonwPath = Join-Path (Split-Path -Parent $python.Source) "pythonw.exe"
} else {
  $pythonwPath = $pythonw.Source
}

if (-not (Test-Path $pythonwPath)) {
  throw "pythonw.exe was not found next to Python."
}
if (-not (Test-Path $Launcher)) {
  throw "Launcher not found: $Launcher"
}
if (-not (Test-Path $Icon)) {
  throw "Icon not found: $Icon"
}

$desktop = [Environment]::GetFolderPath("Desktop")
$shortcutPath = Join-Path $desktop "Stirling PDF.lnk"
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $pythonwPath
$shortcut.Arguments = "`"$Launcher`""
$shortcut.WorkingDirectory = $Repo
$shortcut.WindowStyle = 7
$shortcut.Description = "Start Docker and open Stirling PDF"
$shortcut.IconLocation = "$Icon,0"
$shortcut.Save()

Write-Host "Created $shortcutPath"
