# PowerShell 7+, Windows or Linux. Uses disposable profiles, leaves your
# real Claude/Codex configuration alone, and runs no authenticated model call.
[CmdletBinding()]
param(
    [ValidateSet('both', 'claude', 'codex')]
    [string]$HostName = 'both',
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Smoke = Join-Path $PSScriptRoot 'plugin_install_smoke.py'
Push-Location -LiteralPath $Root
try {
    & $Python (Join-Path $PSScriptRoot 'test_plugin.py')
    if ($LASTEXITCODE -ne 0) { throw "Manifest tests failed ($LASTEXITCODE)" }

    & $Python $Smoke --host $HostName
    if ($LASTEXITCODE -ne 0) { throw "Plugin installation smoke failed ($LASTEXITCODE)" }
}
finally {
    Pop-Location
}
