# Recovers AntiCensor on PC after a Spotify auto-update.
#
# Spotify replaces its UI bundle (xpui.spa) on every update, which invalidates the
# Spicetify patch and makes the extension disappear. Spicetify also refuses to
# apply because its stored backup version no longer matches the installed client.
#
# This script:
#   1) closes Spotify if it is running
#   2) when versions differ: moves the old patch/backup aside and makes a fresh backup
#   3) runs `spicetify apply`
#   4) copies the latest AntiCensor.js and verifies the injection
#
# Run (NORMAL PowerShell, NOT as administrator):
#   powershell -ExecutionPolicy Bypass -File "C:\Users\a\.gemini\antigravity\scratch\AntiCensor-iOS\tools\fix_pc_after_spotify_update.ps1"
param(
    [string]$Spicetify = "$env:LOCALAPPDATA\spicetify\spicetify.exe",
    [string]$RepoExt = (Join-Path $PSScriptRoot "..\spicetify\AntiCensor.js")
)

$ErrorActionPreference = "Continue"

$identity  = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = New-Object Security.Principal.WindowsPrincipal($identity)
if ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host "ERROR: do not run this as administrator (Spicetify would break Spotify)." -ForegroundColor Red
    Write-Host "Open a normal PowerShell: Win+R -> powershell -> Enter."
    exit 2
}

if (-not (Test-Path $Spicetify)) { throw "spicetify.exe not found: $Spicetify" }
if (-not (Test-Path $RepoExt))   { throw "extension not found: $RepoExt" }

$spotifyPath = Join-Path $env:APPDATA "Spotify\Spotify.exe"
$appsDir     = Join-Path $env:APPDATA "Spotify\Apps"
$spicetifyDir = Join-Path $env:APPDATA "spicetify"
$configPath  = Join-Path $spicetifyDir "config-xpui.ini"
$backupDir   = Join-Path $spicetifyDir "Backup"
$xpuiDir     = Join-Path $appsDir "xpui"

$clientVersion = (Get-Item $spotifyPath).VersionInfo.FileVersion
Write-Host "Spotify client: $clientVersion"

$backupVersion = ""
if (Test-Path $configPath) {
    $line = (Get-Content $configPath | Select-String -Pattern '^version\s*=' | Select-Object -Last 1)
    if ($line) { $backupVersion = ($line.Line -replace '^version\s*=\s*', '').Trim() }
}
Write-Host "Spicetify backup: $backupVersion"

$mismatch = ($backupVersion -eq "" -or -not $clientVersion.StartsWith(($backupVersion -split '\.g')[0]))

if (Get-Process Spotify -ErrorAction SilentlyContinue) {
    Write-Host "closing Spotify..."
    Stop-Process -Name Spotify -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 4
}

if ($mismatch) {
    Write-Host "versions differ -> rebuilding backup for the new client"
    $ts = Get-Date -Format "yyyyMMdd-HHmmss"
    if (Test-Path $xpuiDir) {
        $dest = "$xpuiDir.old-$ts"
        if (Test-Path $dest) { Remove-Item $dest -Recurse -Force -ErrorAction SilentlyContinue }
        Move-Item $xpuiDir $dest
        Write-Host "moved old patch: $dest"
    }
    if (Test-Path $backupDir) {
        $dest = "$backupDir.old-$ts"
        if (Test-Path $dest) { Remove-Item $dest -Recurse -Force -ErrorAction SilentlyContinue }
        Move-Item $backupDir $dest
        Write-Host "moved old backup: $dest"
    }
    & $Spicetify backup | Out-Null
    if (-not (Test-Path $backupDir)) {
        Write-Host "backup failed. Reinstall Spotify once, then run this script again." -ForegroundColor Red
        exit 3
    }
    Write-Host "fresh backup created"
}

# latest extension
$extDir = Join-Path $spicetifyDir "Extensions"
New-Item -ItemType Directory -Force -Path $extDir | Out-Null
Copy-Item $RepoExt (Join-Path $extDir "AntiCensor.js") -Force
Write-Host "extension copied"

Write-Host "applying patches..."
& $Spicetify apply | Out-Null
$applyExit = $LASTEXITCODE

$extInjected = Join-Path $xpuiDir "extensions\AntiCensor.js"
if (Test-Path $extInjected) {
    Write-Host ("OK: injected extension " + (Get-Item $extInjected).Length + " bytes")
    Write-Host "Start Spotify now."
} else {
    Write-Host "apply failed (exit $applyExit). Try 'spicetify restore' + reinstall Spotify." -ForegroundColor Red
    exit 4
}
