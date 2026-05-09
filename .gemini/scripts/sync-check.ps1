# sync-check.ps1 — detect canvas-vs-code drift on Edit/Write operations.
#
# Same contract as sync-check.sh — best-effort drift detection; never modifies
# code or canvas; writes drift markers to status.yaml.gates.gate_7.canvas_drift.

[CmdletBinding()]
param(
  [Parameter(Mandatory=$true, Position=0)][string]$ChangedFile
)

$ErrorActionPreference = 'SilentlyContinue'

$Root = if ($env:PRAXIS_ROOT) { $env:PRAXIS_ROOT } else { (Get-Location).Path }
$StatusPath = Join-Path $Root "_praxis-output\status.yaml"

if (-not (Test-Path $StatusPath)) { exit 0 }
if (-not (Get-Module -ListAvailable -Name powershell-yaml)) { exit 0 }

Import-Module powershell-yaml
$Yaml = Get-Content -Raw -Encoding utf8 $StatusPath | ConvertFrom-Yaml

$ActiveStory = $Yaml.current.story
if (-not $ActiveStory) { exit 0 }

$Level = if ($Yaml.project.level) { $Yaml.project.level } else { 'auto' }
$CanvasPath = $null

switch ($Level) {
  { $_ -in 0, 1, '0', '1' } {
    $CanvasPath = ".gemini\specs\$ActiveStory.md"
  }
  { $_ -in 2, '2' } {
    $found = Get-ChildItem -Path "_praxis-output\stories\epics" -Recurse -Filter "$ActiveStory.md" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { $CanvasPath = $found.FullName.Replace($Root + '\', '') }
  }
  { $_ -in 3, 4, '3', '4' } {
    $storyFile = Get-ChildItem -Path "_praxis-output\stories\epics" -Recurse -Filter "$ActiveStory.md" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($storyFile) {
      $content = Get-Content -Raw $storyFile.FullName
      if ($content -match '(?m)^canvas_path:\s*"?([^"\r\n]+)"?') {
        $CanvasPath = $Matches[1].Trim()
      }
    }
  }
}

if (-not $CanvasPath) { exit 0 }
$CanvasFull = Join-Path $Root $CanvasPath
if (-not (Test-Path $CanvasFull)) { exit 0 }

$CanvasContent = Get-Content -Raw $CanvasFull

if ($CanvasContent -notlike "*$ChangedFile*") {
  if (-not $Yaml.gates) { $Yaml.gates = @{} }
  if (-not $Yaml.gates.gate_7) { $Yaml.gates.gate_7 = @{} }
  $Yaml.gates.gate_7.canvas_drift = @{
    detected = $true
    story_id = $ActiveStory
    diff_files = @($ChangedFile)
  }
  $Yaml | ConvertTo-Yaml | Set-Content -Path $StatusPath -Encoding utf8
  Write-Output "sync-check: drift detected - $ChangedFile not in canvas section S of $ActiveStory. Run /spdd:sync (refactor) or /spdd:prompt-update (behavior change)."
  exit 0
}

# Behavioral heuristic on git diff
if (Get-Command git -ErrorAction SilentlyContinue) {
  Push-Location $Root
  $isRepo = (git rev-parse 2>$null; $LASTEXITCODE -eq 0)
  if ($isRepo) {
    $diff = git diff --no-color -- $ChangedFile 2>$null
    if ($diff) {
      $behavioral = ($diff | Select-String -Pattern '^\+[^+].*\b(if|for|while|switch|raise|throw|return|def |function |fn |async function)\b' -AllMatches).Count
      if ($behavioral -gt 0) {
        Write-Output "sync-check: behavioral change detected in $ChangedFile - recommend /spdd:prompt-update (SYNC-1) BEFORE next gate."
      } else {
        Write-Output "sync-check: structural change detected in $ChangedFile - recommend /spdd:sync (SYNC-2) before next gate."
      }
    }
  }
  Pop-Location
}
