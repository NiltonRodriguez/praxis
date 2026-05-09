# gate-verdict.ps1 — write a gate verdict block to _praxis-output/status.yaml.
#
# Usage:
#   gate-verdict.ps1 -Gate <N> -Status <pass|fail|blocked|unknown> [options]
#
# Same contract as gate-verdict.sh — pure status-writer, no routing decisions.
#
# Dependencies: powershell-yaml module — install with `Install-Module powershell-yaml`.

[CmdletBinding()]
param(
  [Parameter(Mandatory=$true)][int]$Gate,
  [Parameter(Mandatory=$true)][ValidateSet('pass','fail','blocked','unknown')][string]$Status,
  [int]$Score,
  [int]$BlockingFindings,
  [string[]]$ReasonCode,
  [string[]]$ReasonDetail,
  [string[]]$ReasonArtifact,
  [string]$CanvasDriftStory,
  [string[]]$DiffFile
)

$ErrorActionPreference = 'Stop'

if (-not (Get-Module -ListAvailable -Name powershell-yaml)) {
  Write-Error "gate-verdict: powershell-yaml module is required. Install with: Install-Module powershell-yaml -Scope CurrentUser"
  exit 2
}
Import-Module powershell-yaml

$Root = if ($env:PRAXIS_ROOT) { $env:PRAXIS_ROOT } else { (Get-Location).Path }
$StatusPath = Join-Path $Root "_praxis-output\status.yaml"

if (-not (Test-Path $StatusPath)) {
  Write-Error "gate-verdict: $StatusPath not found"
  exit 2
}

$Now = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")

$Yaml = Get-Content -Raw -Encoding utf8 $StatusPath | ConvertFrom-Yaml

if (-not $Yaml.gates) { $Yaml.gates = @{} }
$GateKey = "gate_$Gate"
if (-not $Yaml.gates.$GateKey) { $Yaml.gates.$GateKey = @{} }

$Yaml.gates.$GateKey.status = $Status
$Yaml.gates.$GateKey.last_run = $Now

# Reasons
$Reasons = @()
if ($ReasonCode) {
  for ($i = 0; $i -lt $ReasonCode.Count; $i++) {
    $Reasons += @{
      code = $ReasonCode[$i]
      detail = if ($ReasonDetail -and $i -lt $ReasonDetail.Count) { $ReasonDetail[$i] } else { "" }
      artifact = if ($ReasonArtifact -and $i -lt $ReasonArtifact.Count) { $ReasonArtifact[$i] } else { "" }
    }
  }
}
$Yaml.gates.$GateKey.reasons = $Reasons

if ($PSBoundParameters.ContainsKey('Score')) { $Yaml.gates.$GateKey.score = $Score }
if ($PSBoundParameters.ContainsKey('BlockingFindings')) { $Yaml.gates.$GateKey.blocking_findings = $BlockingFindings }

if ($CanvasDriftStory) {
  $Yaml.gates.$GateKey.canvas_drift = @{
    detected = $true
    story_id = $CanvasDriftStory
    diff_files = if ($DiffFile) { $DiffFile } else { @() }
  }
}

# Map gate → phase and update phase status
$PhaseMap = @{
  1='discover'; 2='plan'; 3='validate'; 4='architect'; 5='design';
  6='stories'; 7='build'; 8='test'; 9='review'; 10='retro'
}
$PhaseName = $PhaseMap[$Gate]
if ($PhaseName) {
  if (-not $Yaml.phases) { $Yaml.phases = @{} }
  if (-not $Yaml.phases.$PhaseName) { $Yaml.phases.$PhaseName = @{} }
  switch ($Status) {
    'pass'    { $Yaml.phases.$PhaseName.status = 'completed' }
    'fail'    { $Yaml.phases.$PhaseName.status = 'blocked' }
    'blocked' { $Yaml.phases.$PhaseName.status = 'blocked' }
  }
}

# Bump gates_passed on pass
if ($Status -eq 'pass') {
  if (-not $Yaml.metrics) { $Yaml.metrics = @{} }
  $current = if ($Yaml.metrics.gates_passed) { $Yaml.metrics.gates_passed } else { 0 }
  $Yaml.metrics.gates_passed = $current + 1
}

# Write back
$Yaml | ConvertTo-Yaml | Set-Content -Path $StatusPath -Encoding utf8

Write-Output "gate-verdict: $GateKey = $Status (written to _praxis-output/status.yaml)"
