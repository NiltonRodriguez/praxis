#!/usr/bin/env bash
# audit-canvas.sh — append a canvas_events: entry to the per-session audit file.
#
# Usage:
#   audit-canvas.sh --story <id> --canvas-path <path> --event <created|updated|synced>
#                   --trigger <stories:breakdown|spdd:prompt-update|spdd:sync|gate-7-fail|gate-8-fail|manual>
#                   [--sync-direction <SYNC-1|SYNC-2>]
#                   [--sections-changed "R,E,A,S,O,N,Safeguards"]
#                   [--reason-code <CODE>]    # for gate-triggered updates
#                   [--actor <scrum-master|code-reviewer|human>]
#
# No LLM in this path. Writes a single YAML entry to:
#   _praxis-output/audit/session-{YYYY-MM-DD}.yaml under canvas_events:
#
# Optionally also writes to canvas_health.audit_events_dir (per config.yaml).

set -euo pipefail

ROOT_DIR="${PRAXIS_ROOT:-$(pwd)}"
AUDIT_DIR="${ROOT_DIR}/_praxis-output/audit"
CONFIG_FILE="${ROOT_DIR}/_praxis/config.yaml"

STORY_ID=""
CANVAS_PATH=""
EVENT=""
TRIGGER=""
SYNC_DIRECTION=""
SECTIONS=""
REASON_CODE=""
ACTOR="scrum-master"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --story) STORY_ID="$2"; shift 2 ;;
    --canvas-path) CANVAS_PATH="$2"; shift 2 ;;
    --event) EVENT="$2"; shift 2 ;;
    --trigger) TRIGGER="$2"; shift 2 ;;
    --sync-direction) SYNC_DIRECTION="$2"; shift 2 ;;
    --sections-changed) SECTIONS="$2"; shift 2 ;;
    --reason-code) REASON_CODE="$2"; shift 2 ;;
    --actor) ACTOR="$2"; shift 2 ;;
    *) echo "audit-canvas: unknown arg $1" >&2; exit 2 ;;
  esac
done

[[ -z "$STORY_ID" || -z "$EVENT" || -z "$TRIGGER" ]] && {
  echo "audit-canvas: --story, --event, --trigger required" >&2
  exit 2
}

mkdir -p "$AUDIT_DIR"

DATE=$(date -u +"%Y-%m-%d")
NOW=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
SESSION_FILE="$AUDIT_DIR/session-${DATE}.yaml"

# ULID-ish id (fallback to timestamp + short random)
EVT_ID="evt-$(date -u +%Y%m%dT%H%M%S)-$(LC_ALL=C tr -dc 'a-z0-9' </dev/urandom | head -c8)"

# Compute diff hash (sha256) — empty hash for "created"
DIFF_HASH="sha256:0000000000000000000000000000000000000000000000000000000000000000"
if [[ "$EVENT" != "created" && -f "$ROOT_DIR/$CANVAS_PATH" ]]; then
  DIFF_HASH="sha256:$(sha256sum "$ROOT_DIR/$CANVAS_PATH" | awk '{print $1}')"
fi

# Build sections array
SECTIONS_YAML="[]"
if [[ -n "$SECTIONS" ]]; then
  SECTIONS_YAML="["
  IFS=',' read -ra ARR <<< "$SECTIONS"
  for i in "${!ARR[@]}"; do
    [[ $i -gt 0 ]] && SECTIONS_YAML+=", "
    SECTIONS_YAML+="\"${ARR[$i]// /}\""
  done
  SECTIONS_YAML+="]"
fi

# Sync direction value
SYNC_DIR_VAL="null"
[[ -n "$SYNC_DIRECTION" ]] && SYNC_DIR_VAL="\"$SYNC_DIRECTION\""

# Gate context block (only when reason code present)
GATE_CTX=""
if [[ -n "$REASON_CODE" ]]; then
  GATE=""
  case "$TRIGGER" in
    gate-7-fail) GATE=7 ;;
    gate-8-fail) GATE=8 ;;
  esac
  if [[ -n "$GATE" ]]; then
    GATE_CTX="    gate_context:
      gate: ${GATE}
      reason_code: \"${REASON_CODE}\""
  fi
fi

# Initialize file with canvas_events: header if absent
if [[ ! -f "$SESSION_FILE" ]]; then
  cat > "$SESSION_FILE" <<EOF
# PRAXIS audit — session ${DATE}
session_date: "${DATE}"
canvas_events: []
EOF
fi

# Ensure canvas_events: key exists
if ! grep -q '^canvas_events:' "$SESSION_FILE"; then
  echo "" >> "$SESSION_FILE"
  echo "canvas_events: []" >> "$SESSION_FILE"
fi

# Append the entry. We do this with yq for safety if available; fall back to text append.
ENTRY_YAML="  - id: \"${EVT_ID}\"
    timestamp: \"${NOW}\"
    story_id: \"${STORY_ID}\"
    canvas_path: \"${CANVAS_PATH}\"
    event: \"${EVENT}\"
    sync_direction: ${SYNC_DIR_VAL}
    trigger: \"${TRIGGER}\"
    sections_changed: ${SECTIONS_YAML}
    diff_hash: \"${DIFF_HASH}\"
    actor: \"${ACTOR}\"
${GATE_CTX}"

if command -v yq >/dev/null 2>&1; then
  # Use yq merge: write entry to temp, then merge
  TMP=$(mktemp)
  cat > "$TMP" <<EOF
canvas_events:
${ENTRY_YAML}
EOF
  yq -i '.canvas_events += load("'"$TMP"'") | .canvas_events' "$SESSION_FILE" 2>/dev/null || {
    # Fallback to plain append if yq fails
    sed -i.bak 's/^canvas_events: \[\]$/canvas_events:/' "$SESSION_FILE" 2>/dev/null || true
    echo "${ENTRY_YAML}" >> "$SESSION_FILE"
  }
  rm -f "$TMP" "$SESSION_FILE.bak"
else
  sed -i.bak 's/^canvas_events: \[\]$/canvas_events:/' "$SESSION_FILE" 2>/dev/null || true
  echo "${ENTRY_YAML}" >> "$SESSION_FILE"
  rm -f "$SESSION_FILE.bak"
fi

# Optional: also write to canvas_health.audit_events_dir
if command -v yq >/dev/null 2>&1 && [[ -f "$CONFIG_FILE" ]]; then
  EVENTS_DIR=$(yq '.canvas_health.audit_events_dir // ""' "$CONFIG_FILE")
  if [[ -n "$EVENTS_DIR" && "$EVENTS_DIR" != "null" && "$EVENTS_DIR" != "\"\"" ]]; then
    EVENTS_DIR_CLEAN="${EVENTS_DIR//\"/}"
    mkdir -p "${ROOT_DIR}/${EVENTS_DIR_CLEAN}"
    EVENTS_FILE="${ROOT_DIR}/${EVENTS_DIR_CLEAN}/${DATE}.yaml"
    if [[ ! -f "$EVENTS_FILE" ]]; then
      echo "canvas_events:" > "$EVENTS_FILE"
    fi
    echo "${ENTRY_YAML}" >> "$EVENTS_FILE"
  fi
fi

# Update status.yaml metrics counters (best-effort)
if command -v yq >/dev/null 2>&1 && [[ -f "${ROOT_DIR}/_praxis-output/status.yaml" ]]; then
  case "$EVENT" in
    updated)
      yq -i '.metrics.canvas_updates = (.metrics.canvas_updates // 0) + 1' "${ROOT_DIR}/_praxis-output/status.yaml"
      [[ "$SYNC_DIRECTION" == "SYNC-1" ]] && yq -i '.metrics.sync_1_count = (.metrics.sync_1_count // 0) + 1' "${ROOT_DIR}/_praxis-output/status.yaml"
      ;;
    synced)
      yq -i '.metrics.sync_2_count = (.metrics.sync_2_count // 0) + 1' "${ROOT_DIR}/_praxis-output/status.yaml"
      ;;
  esac
fi

echo "audit-canvas: ${EVT_ID} (${EVENT}, ${TRIGGER}) → ${SESSION_FILE}"
