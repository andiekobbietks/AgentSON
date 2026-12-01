# Install AgentSON from the current repository
$ErrorActionPreference = "Stop"

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { $python = Get-Command py -ErrorAction SilentlyContinue }
if (-not $python) { throw "Python was not found. Install Python 3.10+ and ensure it is on PATH." }

& $python.Source -m pip install -e .
if ($LASTEXITCODE -ne 0) { throw "AgentSON installation failed." }

Write-Host "AgentSON installation completed." -ForegroundColor Green
Write-Host "Run: agentson --help" -ForegroundColor Cyan
