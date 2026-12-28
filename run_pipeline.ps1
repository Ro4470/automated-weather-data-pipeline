
$ErrorActionPreference = "Stop"

# Locate this project, regardless of where PowerShell starts.
$ProjectRoot = $PSScriptRoot

Set-Location $ProjectRoot

# Read the local database password.
$PasswordLine = Get-Content ".env" |
    Where-Object { $_ -match '^POSTGRES_PASSWORD=' } |
    Select-Object -First 1

if (-not $PasswordLine) {
    throw "POSTGRES_PASSWORD is missing from .env"
}

$env:POSTGRES_PASSWORD = $PasswordLine.Substring(
    "POSTGRES_PASSWORD=".Length
)

# Use this project's Python environment.
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$Script = Join-Path $ProjectRoot "src\load_weather.py"

# Keep execution logs.
$LogDirectory = Join-Path $ProjectRoot "logs"

New-Item -ItemType Directory -Force -Path $LogDirectory |
    Out-Null

$LogFile = Join-Path $LogDirectory "pipeline.log"

$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

Add-Content $LogFile "[$Timestamp] Pipeline started"

$PreviousPreference = $ErrorActionPreference

try {
    $ErrorActionPreference = "Continue"

    & $Python $Script *>> $LogFile

    $ExitCode = $LASTEXITCODE
}
finally {
    $ErrorActionPreference = $PreviousPreference
}

$ExitCode = $LASTEXITCODE

$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

Add-Content $LogFile "[$Timestamp] Exit code: $ExitCode"

exit $ExitCode