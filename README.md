powershell -ExecutionPolicy Bypass -File .\setup.ps1
cd task_tracker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"   # вставьте в SECRET_KEY в .env
psql -U postgres -c "CREATE DATABASE task_tracker;"
psql -U postgres -d task_tracker -f db/init.sql
uvicorn app.main:app --reload --port 8000

# start.ps1 - TaskTracker: bootstrap + run
[CmdletBinding()]
param(
    [string]$DbHost = 'localhost',
    [int]$DbPort = 5432,
    [string]$DbName = 'task_tracker',
    [string]$DbUser = 'postgres',
    [string]$DbPassword = $env:PGPASSWORD,
    [int]$Port = 8000,
    [switch]$ResetDb,
    [switch]$SkipDb,
    [switch]$NewSecretKey
)

$ErrorActionPreference = 'Stop'

chcp 65001 > $null
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'

function Info($m) { Write-Host "[*] $m" -ForegroundColor Cyan }
function Ok($m)   { Write-Host "[+] $m" -ForegroundColor Green }
function Warn($m) { Write-Host "[!] $m" -ForegroundColor Yellow }
function Die($m)  { Write-Host "[x] $m" -ForegroundColor Red; exit 1 }

function Write-Utf8NoBom([string]$Path, [string]$Text) {
    [System.IO.File]::WriteAllText($Path, $Text, [System.Text.UTF8Encoding]::new($false))
}

function Test-EnvKey([string]$Text, [string]$Key) {
    return $Text -match "(?m)^\s*$Key\s*="
}

function Set-EnvKey([string]$Text, [string]$Key, [string]$Value) {
    $safe = $Value.Replace('$', '$$')
    return [regex]::Replace($Text, "(?m)^\s*$Key\s*=.*$", "$Key=$safe")
}

# --- locate project ---------------------------------------------------------
$root = $PSScriptRoot
if (-not (Test-Path (Join-Path $root 'requirements.txt'))) {
    $nested = Join-Path $root 'task_tracker'
    if (Test-Path (Join-Path $nested 'requirements.txt')) { $root = $nested }
    else { Die "requirements.txt not found in $root or $nested" }
}
Set-Location $root
Info "Project: $root"

# --- venv ------------------------------------------------------------------
$venvPy = Join-Path $root 'venv\Scripts\python.exe'
if (-not (Test-Path $venvPy)) {
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) { Die "python not found in PATH" }
    Info "Creating venv..."
    python -m venv venv
    if (-not (Test-Path $venvPy)) { Die "venv creation failed" }
    Ok "venv created"
}

Info "Installing dependencies..."
& $venvPy -m pip install --disable-pip-version-check -q -r requirements.txt
if ($LASTEXITCODE -ne 0) { Die "pip install failed" }
Ok "dependencies ready"

# --- .env ------------------------------------------------------------------
$envPath = Join-Path $root '.env'
if (-not (Test-Path $envPath)) {
    if (-not (Test-Path '.env.example')) { Die ".env.example not found" }
    Copy-Item '.env.example' '.env'
    Ok ".env created from .env.example"
}
$envText = Get-Content $envPath -Raw
if ($null -eq $envText) { $envText = '' }

# SECRET_KEY: regenerate if missing / short / placeholder-like
$needKey = $true
$m = [regex]::Match($envText, '(?m)^\s*SECRET_KEY\s*=(.*)$')
if ($m.Success) {
    $current = $m.Groups[1].Value.Trim().Trim('"').Trim("'")
    if ($current.Length -ge 32 -and $current -notmatch '(?i)change|placeholder|example|replace|your|secret_key|xxx') {
        $needKey = $false
    }
}
if ($NewSecretKey) { $needKey = $true }

if ($needKey) {
    $key = (& $venvPy -c "import secrets; print(secrets.token_urlsafe(48))").Trim()
    if (-not $key) { Die "failed to generate SECRET_KEY" }
    if (Test-EnvKey $envText 'SECRET_KEY') {
        $envText = Set-EnvKey $envText 'SECRET_KEY' $key
    } else {
        $envText = $envText.TrimEnd() + "`r`nSECRET_KEY=$key`r`n"
    }
    Ok "SECRET_KEY generated (value not shown)"
} else {
    Ok "SECRET_KEY already set"
}

# DB settings: update only keys that already exist in .env
$dbMap = [ordered]@{
    DB_HOST     = $DbHost
    DB_PORT     = "$DbPort"
    DB_NAME     = $DbName
    DB_USER     = $DbUser
    DB_PASSWORD = $DbPassword
}
$missing = @()
foreach ($k in $dbMap.Keys) {
    if (Test-EnvKey $envText $k) {
        if ($k -eq 'DB_PASSWORD' -and -not $DbPassword) { continue }
        $envText = Set-EnvKey $envText $k $dbMap[$k]
    } else { $missing += $k }
}
Write-Utf8NoBom $envPath $envText
Ok ".env saved (UTF-8, no BOM)"
if ($missing.Count -gt 0) {
    Warn "Keys not present in .env (check naming in app/config.py): $($missing -join ', ')"
    $names = [regex]::Matches($envText, '(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=') |
             ForEach-Object { $_.Groups[1].Value }
    Info "Keys found in .env: $($names -join ', ')"
}

# --- database --------------------------------------------------------------
if (-not $SkipDb) {
    if (-not (Get-Command psql -ErrorAction SilentlyContinue)) {
        Warn "psql not found in PATH - skipping DB step. Use -SkipDb to silence."
    } else {
        if (-not $DbPassword) {
            $sec = Read-Host "Password for PostgreSQL user '$DbUser'" -AsSecureString
            $DbPassword = [System.Net.NetworkCredential]::new('', $sec).Password
            if (Test-EnvKey $envText 'DB_PASSWORD') {
                $envText = Set-EnvKey $envText 'DB_PASSWORD' $DbPassword
                Write-Utf8NoBom $envPath $envText
            }
        }
        $env:PGPASSWORD = $DbPassword
        try {
            $common = @('-h', $DbHost, '-p', "$DbPort", '-U', $DbUser, '-v', 'ON_ERROR_STOP=1')

            $exists = (& psql @common -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='$DbName'") 2>&1
            if ($LASTEXITCODE -ne 0) { Die "Cannot connect to PostgreSQL as '$DbUser'. Check password / service." }
            if ("$exists".Trim() -ne '1') {
                Info "Creating database '$DbName'..."
                & psql @common -d postgres -c "CREATE DATABASE `"$DbName`""
                if ($LASTEXITCODE -ne 0) { Die "CREATE DATABASE failed" }
                Ok "database created"
            } else { Ok "database '$DbName' exists" }

            if ($ResetDb) {
                if (Test-Path 'db\reset.sql') {
                    Warn "Applying db/reset.sql (data loss)"
                    & psql @common -d $DbName -f 'db\reset.sql'
                    if ($LASTEXITCODE -ne 0) { Die "reset.sql failed" }
                } else { Warn "db/reset.sql not found - skipped" }
            }

            $tables = (& psql @common -d $DbName -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema='public'")
            if ("$tables".Trim() -eq '0' -or $ResetDb) {
                Info "Applying db/init.sql..."
                & psql @common -d $DbName -f 'db\init.sql'
                if ($LASTEXITCODE -ne 0) { Die "init.sql failed" }
                Ok "schema applied"
            } else { Ok "schema already present ($tables tables) - init.sql skipped" }
        }
        finally {
            Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue
        }
    }
}

# --- run -------------------------------------------------------------------
Ok "Starting uvicorn on http://127.0.0.1:$Port"
Info "Docs: http://127.0.0.1:$Port/docs   UI: http://127.0.0.1:$Port/   Ctrl+C to stop"
& $venvPy -m uvicorn app.main:app --reload --port $Port