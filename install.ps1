# install.ps1 — Windows installer for move-files
# Run with: powershell -ExecutionPolicy Bypass -File install.ps1

$ErrorActionPreference = "Stop"

$Repo       = "https://raw.githubusercontent.com/jensrot/move-files/main"
$InstallDir = "$env:LOCALAPPDATA\move-files"
$VenvDir    = "$InstallDir\.venv"
$BinDir     = "$env:LOCALAPPDATA\Programs\move-files"
$Launcher   = "$BinDir\move-files.bat"

Write-Host "Installing move-files ..."

# Download the script (WebClient works on older PowerShell/TLS stacks unlike Invoke-WebRequest)
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
(New-Object System.Net.WebClient).DownloadFile("$Repo/move-files.py", "$InstallDir\move-files.py")

# Recreate the venv if missing or broken
if (-not (Test-Path "$VenvDir\Scripts\python.exe")) {
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue $VenvDir
    python -m venv $VenvDir
}
& "$VenvDir\Scripts\pip" install --quiet --upgrade pip
& "$VenvDir\Scripts\pip" install --quiet click

# Create a .bat launcher so move-files works from any terminal
New-Item -ItemType Directory -Force -Path $BinDir | Out-Null
@"
@echo off
"$VenvDir\Scripts\python.exe" "$InstallDir\move-files.py" %*
"@ | Set-Content $Launcher

# Offer to add BinDir to the user PATH if not already there
$userPath = [Environment]::GetEnvironmentVariable("PATH", "User")
if ($userPath -notlike "*$BinDir*") {
    Write-Host ""
    Write-Host "NOTE: Adding $BinDir to your user PATH ..."
    [Environment]::SetEnvironmentVariable("PATH", "$userPath;$BinDir", "User")
    Write-Host "Restart your terminal for the change to take effect."
}

Write-Host "Done. Try:  move-files --help"
