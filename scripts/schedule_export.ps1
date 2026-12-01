# Schedule a local OpenCode export. Review the output directory before enabling.
$ErrorActionPreference = "Stop"

$taskName = "AgentSON Auto-Export"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$scriptPath = Join-Path $repoRoot "scripts/auto_export.py"
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { $python = Get-Command py -ErrorAction SilentlyContinue }
if (-not $python) { throw "Python was not found on PATH." }
if (-not (Test-Path $scriptPath -PathType Leaf)) { throw "Export script not found: $scriptPath" }

$outputDirectory = Join-Path $env:USERPROFILE "AgentSON-Exports"
New-Item -ItemType Directory -Force -Path $outputDirectory | Out-Null
$arguments = "`"$scriptPath`" --output `"$outputDirectory`""
$action = New-ScheduledTaskAction -Execute $python.Source -Argument $arguments
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description "Export local OpenCode sessions to a user-selected directory"
Write-Host "Scheduled task '$taskName' created. Exports will be written to: $outputDirectory"
