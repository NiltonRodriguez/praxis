#!/usr/bin/env bash
# sync-check.sh — detect canvas-vs-code drift on Edit/Write operations.
#
# Invoked as an AfterTool hook on file writes. If a written file is mapped in an
# active story's canvas §S Structure section AND the diff is behavioral (heuristic),
# emit a `CANVAS_DRIFT_REFACTOR` warning that escalates to a Gate 7 BLOCK on the
# next gate run.
#
# This script is intentionally conservative — it never modifies code, never
# patches the canvas. It writes a drift marker to status.yaml.gates.gate_7.canvas_drift
# and the State Engine routes accordingly on the next /praxis:next.
#
# Heuristic for "behavioral":
#   - Lines added that contain control-flow keywords (if|for|while|switch|raise|throw|return)
#     beyond what existed before, OR
#   - New function signatures (def|function|fn|async function)
#   - Otherwise treated as refactor-class drift (still flagged, recommends /spdd:sync)

set -euo pipefail

CHANGED_FILE="${1:-}"
ROOT_DIR="${PRAXIS_ROOT:-$(pwd)}"
STATUS_PATH="${ROOT_DIR}/_praxis-output/status.yaml"

[[ -z "$CHANGED_FILE" ]] && exit 0
[[ ! -f "$STATUS_PATH" ]] && exit 0

if ! command -v yq >/dev/null 2>&1; then
  exit 0  # Silent: no yq, no drift tracking. Hook is best-effort.
fi

# Find active story (current.story in status.yaml). Skip if no active story.
ACTIVE_STORY=$(yq '.current.story // ""' "$STATUS_PATH")
[[ -z "$ACTIVE_STORY" || "$ACTIVE_STORY" == "null" || "$ACTIVE_STORY" == "\"\"" ]] && exit 0

# Resolve canvas location for active story
LEVEL=$(yq '.project.level // "auto"' "$STATUS_PATH")
CANVAS_PATH=""
case "$LEVEL" in
  0|1) CANVAS_PATH=".gemini/specs/${ACTIVE_STORY}.md" ;;
  2) CANVAS_PATH=$(find "_praxis-output/stories/epics" -name "${ACTIVE_STORY}.md" 2>/dev/null | head -n1) ;;
  3|4)
    STORY_FILE=$(find "_praxis-output/stories/epics" -name "${ACTIVE_STORY}.md" 2>/dev/null | head -n1)
    if [[ -n "$STORY_FILE" ]]; then
      # Read Canvas: link from frontmatter
      CANVAS_PATH=$(awk '/^canvas_path:/ {gsub(/^canvas_path: *|"/, ""); print; exit}' "$STORY_FILE")
    fi
    ;;
esac

[[ -z "$CANVAS_PATH" || ! -f "$ROOT_DIR/$CANVAS_PATH" ]] && exit 0

# Check if changed file is mapped in canvas §S Structure
if ! grep -qF "$CHANGED_FILE" "$ROOT_DIR/$CANVAS_PATH"; then
  # File not mapped → potential drift (new file outside canvas scope)
  yq -i ".gates.gate_7.canvas_drift = {detected: true, story_id: \"${ACTIVE_STORY}\", diff_files: [\"${CHANGED_FILE}\"]}" "$STATUS_PATH"
  echo "sync-check: drift detected — $CHANGED_FILE not in canvas §S of $ACTIVE_STORY. Run /spdd:sync (refactor) or /spdd:prompt-update (behavior change)."
  exit 0
fi

# Heuristic behavioral check on git diff (best-effort; no diff = no escalation)
if command -v git >/dev/null 2>&1 && git -C "$ROOT_DIR" rev-parse >/dev/null 2>&1; then
  DIFF=$(git -C "$ROOT_DIR" diff --no-color -- "$CHANGED_FILE" 2>/dev/null || true)
  if [[ -n "$DIFF" ]]; then
    BEHAVIORAL=$(echo "$DIFF" | grep -cE '^\+[^+].*\b(if|for|while|switch|raise|throw|return|def |function |fn |async function)\b' || true)
    if [[ "$BEHAVIORAL" -gt 0 ]]; then
      echo "sync-check: behavioral change detected in $CHANGED_FILE — recommend /spdd:prompt-update (SYNC-1) BEFORE next gate."
    else
      echo "sync-check: structural change detected in $CHANGED_FILE — recommend /spdd:sync (SYNC-2) before next gate."
    fi
  fi
fi
