#!/usr/bin/env bash
# gate-verdict.sh — write a gate verdict block to _praxis-output/status.yaml.
#
# Usage:
#   gate-verdict.sh --gate <N> --status <pass|fail|blocked|unknown> [options]
#
# Options:
#   --score <0-100>             Numeric score (gates 4, 8)
#   --blocking-findings <N>     Count of critical+high findings (gates 7, 9)
#   --reason-code <CODE>        Reason code from orchestration-rules.md §3 (repeatable)
#   --reason-detail <text>      Human-readable detail for the most recent --reason-code
#   --reason-artifact <path>    Path to evidence for the most recent --reason-code
#   --canvas-drift <story-id>   Mark canvas drift detected for the given story (gate 7)
#   --diff-file <path>          A drift-affected file (repeatable, requires --canvas-drift)
#
# The script never makes routing decisions — it only writes the verdict.
# The State Engine reads the verdict from status.yaml on next /status or /praxis:next.
#
# Dependencies: yq (https://github.com/mikefarah/yq) — required.

set -euo pipefail

STATUS_FILE="_praxis-output/status.yaml"
ROOT_DIR="${PRAXIS_ROOT:-$(pwd)}"
STATUS_PATH="${ROOT_DIR}/${STATUS_FILE}"

if ! command -v yq >/dev/null 2>&1; then
  echo "gate-verdict: yq is required (https://github.com/mikefarah/yq)" >&2
  exit 2
fi

if [[ ! -f "$STATUS_PATH" ]]; then
  echo "gate-verdict: $STATUS_PATH not found" >&2
  exit 2
fi

GATE=""
GATE_STATUS=""
SCORE=""
BLOCKING=""
DRIFT_STORY=""
DECLARED_REASONS=()
DECLARED_DETAILS=()
DECLARED_ARTIFACTS=()
DRIFT_FILES=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --gate) GATE="$2"; shift 2 ;;
    --status) GATE_STATUS="$2"; shift 2 ;;
    --score) SCORE="$2"; shift 2 ;;
    --blocking-findings) BLOCKING="$2"; shift 2 ;;
    --reason-code)
      DECLARED_REASONS+=("$2")
      DECLARED_DETAILS+=("")
      DECLARED_ARTIFACTS+=("")
      shift 2
      ;;
    --reason-detail)
      idx=$((${#DECLARED_DETAILS[@]} - 1))
      DECLARED_DETAILS[$idx]="$2"
      shift 2
      ;;
    --reason-artifact)
      idx=$((${#DECLARED_ARTIFACTS[@]} - 1))
      DECLARED_ARTIFACTS[$idx]="$2"
      shift 2
      ;;
    --canvas-drift) DRIFT_STORY="$2"; shift 2 ;;
    --diff-file) DRIFT_FILES+=("$2"); shift 2 ;;
    *) echo "gate-verdict: unknown arg $1" >&2; exit 2 ;;
  esac
done

if [[ -z "$GATE" || -z "$GATE_STATUS" ]]; then
  echo "gate-verdict: --gate and --status are required" >&2
  exit 2
fi

NOW="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

# Build reasons array as YAML
REASONS_YAML="[]"
if [[ ${#DECLARED_REASONS[@]} -gt 0 ]]; then
  REASONS_YAML="["
  for i in "${!DECLARED_REASONS[@]}"; do
    [[ $i -gt 0 ]] && REASONS_YAML+=","
    REASONS_YAML+="{code: \"${DECLARED_REASONS[$i]}\", detail: \"${DECLARED_DETAILS[$i]}\", artifact: \"${DECLARED_ARTIFACTS[$i]}\"}"
  done
  REASONS_YAML+="]"
fi

# Update gate verdict
yq -i ".gates.gate_${GATE}.status = \"${GATE_STATUS}\"" "$STATUS_PATH"
yq -i ".gates.gate_${GATE}.last_run = \"${NOW}\"" "$STATUS_PATH"
yq -i ".gates.gate_${GATE}.reasons = ${REASONS_YAML}" "$STATUS_PATH"

[[ -n "$SCORE" ]] && yq -i ".gates.gate_${GATE}.score = ${SCORE}" "$STATUS_PATH"
[[ -n "$BLOCKING" ]] && yq -i ".gates.gate_${GATE}.blocking_findings = ${BLOCKING}" "$STATUS_PATH"

# Canvas drift block (gate 7 only by convention)
if [[ -n "$DRIFT_STORY" ]]; then
  DRIFT_FILES_YAML="["
  for i in "${!DRIFT_FILES[@]}"; do
    [[ $i -gt 0 ]] && DRIFT_FILES_YAML+=","
    DRIFT_FILES_YAML+="\"${DRIFT_FILES[$i]}\""
  done
  DRIFT_FILES_YAML+="]"
  yq -i ".gates.gate_${GATE}.canvas_drift = {detected: true, story_id: \"${DRIFT_STORY}\", diff_files: ${DRIFT_FILES_YAML}}" "$STATUS_PATH"
fi

# Update phase status: pass → completed; fail/blocked → blocked
PHASE_NAME=""
case "$GATE" in
  1) PHASE_NAME="discover" ;;
  2) PHASE_NAME="plan" ;;
  3) PHASE_NAME="validate" ;;
  4) PHASE_NAME="architect" ;;
  5) PHASE_NAME="design" ;;
  6) PHASE_NAME="stories" ;;
  7) PHASE_NAME="build" ;;
  8) PHASE_NAME="test" ;;
  9) PHASE_NAME="review" ;;
  10) PHASE_NAME="retro" ;;
esac

if [[ -n "$PHASE_NAME" ]]; then
  case "$GATE_STATUS" in
    pass) yq -i ".phases.${PHASE_NAME}.status = \"completed\"" "$STATUS_PATH" ;;
    fail|blocked) yq -i ".phases.${PHASE_NAME}.status = \"blocked\"" "$STATUS_PATH" ;;
  esac
fi

# Bump gates_passed metric on pass
if [[ "$GATE_STATUS" == "pass" ]]; then
  yq -i ".metrics.gates_passed = (.metrics.gates_passed // 0) + 1" "$STATUS_PATH"
fi

echo "gate-verdict: gate_${GATE} = ${GATE_STATUS} (written to ${STATUS_FILE})"
