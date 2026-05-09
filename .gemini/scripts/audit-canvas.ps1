# audit-canvas.ps1 — append a canvas_events: entry to the per-session audit file.
#
# Same contract as audit-canvas.sh.

[CmdletBinding()]
param(
  [Parameter(Mandatory=$true)][string]$Story,
  [Parameter(Mandatory=$true)][ValidateSet('created','updated','synced')][string]$Event,
  [Parameter(Mandatory=$true)][ValidateSet('stories:breakdown','spdd:prompt-update','spdd:sync','gate-7-fail','gate-8-fail','build:quick','build:spec','manual')][string]$Trigger,
  [string]$CanvasPath = "",
  [ValidateSet('SYNC-1','SYNC-2')][string]$SyncDirection,
  [string[]]$SectionsChanged,
  [string]$ReasonCode,
  [ValidateSet('scrum-master','code-reviewer','human')][string]$Actor = 'scrum-master'
)

$ErrorActionPreference = 'Stop'

$Root = if ($env:PRAXIS_ROOT) { $env:PRAXIS_ROOT } else { (Get-Location).Path }
$AuditDir = Join-Path $Root "_praxis-output\audit"
$ConfigFile = Join-Path $Root "_praxis\config.yaml"

if (-not (Test-Path $AuditDir)) { New-Item -ItemType Directory -Path $AuditDir -Force | Out-Null }

$Date = (Get-Date).ToUniversalTime().ToString("yyyy-MM-dd")
$Now  = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
$SessionFile = Join-Path $AuditDir "session-$Date.yaml"

# ULID-ish id
$Random = -join ((1..8) | ForEach-Object { [char][int]((Get-Random -Minimum 0 -Maximum 36) | ForEach-Object { if ($_ -lt 10) { $_ + 48 } else { $_ + 87 } }) })
$EvtId = "evt-$((Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmss'))-$Random"

# Diff hash
$DiffHash = "sha256:0000000000000000000000000000000000000000000000000000000000000000"
if ($Event -ne 'created' -and (Test-Path (Join-Path $Root $CanvasPath))) {
  $DiffHash = "sha256:" + (Get-FileHash -Algorithm SHA256 (Join-Path $Root $CanvasPath)).Hash.ToLower()
}

# Initialize session file if absent
if (-not (Test-Path $SessionFile)) {
  @"
# PRAXIS audit - session $Date
session_date: "$Date"
canvas_events: []
"@ | Set-Content -Path $SessionFile -Encoding utf8
}

# Build entry
$SyncDirYaml = if ($SyncDirection) { "`"$SyncDirection`"" } else { "null" }
$Sections = if ($SectionsChanged) {
  '[' + (($SectionsChanged | ForEach-Object { "`"$_`"" }) -join ', ') + ']'
} else { '[]' }

$GateCtx = ""
if ($ReasonCode) {
  $Gate = switch ($Trigger) {
    'gate-7-fail' { 7 }
    'gate-8-fail' { 8 }
    default { $null }
  }
  if ($Gate) {
    $GateCtx = @"

    gate_context:
      gate: $Gate
      reason_code: "$ReasonCode"
"@
  }
}

$Entry = @"
  - id: "$EvtId"
    timestamp: "$Now"
    story_id: "$Story"
    canvas_path: "$CanvasPath"
    event: "$Event"
    sync_direction: $SyncDirYaml
    trigger: "$Trigger"
    sections_changed: $Sections
    diff_hash: "$DiffHash"
    actor: "$Actor"$GateCtx
"@

# Replace empty array with key, then append
$content = Get-Content -Raw $SessionFile
if ($content -match 'canvas_events:\s*\[\]') {
  $content = $content -replace 'canvas_events:\s*\[\]', "canvas_events:"
  Set-Content -Path $SessionFile -Value $content -Encoding utf8
}
Add-Content -Path $SessionFile -Value $Entry -Encoding utf8

# Optional: dedicated events dir from config
if (Test-Path $ConfigFile) {
  if (Get-Module -ListAvailable -Name powershell-yaml) {
    Import-Module powershell-yaml
    $cfg = Get-Content -Raw -Encoding utf8 $ConfigFile | ConvertFrom-Yaml
    $eventsDir = $cfg.canvas_health.audit_events_dir
    if ($eventsDir) {
      $eventsFull = Join-Path $Root $eventsDir
      if (-not (Test-Path $eventsFull)) { New-Item -ItemType Directory -Path $eventsFull -Force | Out-Null }
      $eventsFile = Join-Path $eventsFull "$Date.yaml"
      if (-not (Test-Path $eventsFile)) {
        Set-Content -Path $eventsFile -Value "canvas_events:" -Encoding utf8
      }
      Add-Content -Path $eventsFile -Value $Entry -Encoding utf8
    }
  }
}

# Update status.yaml metrics
$StatusFile = Join-Path $Root "_praxis-output\status.yaml"
if ((Test-Path $StatusFile) -and (Get-Module -ListAvailable -Name powershell-yaml)) {
  Import-Module powershell-yaml
  $st = Get-Content -Raw -Encoding utf8 $StatusFile | ConvertFrom-Yaml
  if (-not $st.metrics) { $st.metrics = @{} }
  switch ($Event) {
    'updated' {
      $st.metrics.canvas_updates = (if ($st.metrics.canvas_updates) { $st.metrics.canvas_updates } else { 0 }) + 1
      if ($SyncDirection -eq 'SYNC-1') {
        $st.metrics.sync_1_count = (if ($st.metrics.sync_1_count) { $st.metrics.sync_1_count } else { 0 }) + 1
      }
    }
    'synced' {
      $st.metrics.sync_2_count = (if ($st.metrics.sync_2_count) { $st.metrics.sync_2_count } else { 0 }) + 1
    }
  }
  $st | ConvertTo-Yaml | Set-Content -Path $StatusFile -Encoding utf8
}

Write-Output "audit-canvas: $EvtId ($Event, $Trigger) -> $SessionFile"
