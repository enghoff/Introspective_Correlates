#!/usr/bin/env bash
# The single entry point for one OLMo 3.1 32B screen session (docs/olmo32-screen-v1.md), run after setup_pod.sh.
# Censuses run in the fixed order graded (primary), v1 (gate 1), redesign (secondary). For each: a scheduling check,
# its CUDA preflight to its tagged record, its frozen launcher (attempt 1, then attempt 2 only after a resource stop,
# which the launcher itself admits or refuses), and its combined adjudication, written to adjudication-<census>.json
# on success or adjudication-<census>.failed otherwise. A census not started is recorded in skipped-<census>.json.
# Finally decide_olmo32.py writes decision-onpod.json. The launchers and children refuse to run unless the addendum
# is frozen and the tree is clean. The orchestrator's pod fuse is the external termination for everything here.
# Usage: bash run_session.sh <pod fuse time, ISO 8601 UTC>
set -uo pipefail
FUSE="$1"
export IC_OLMO_CHECKPOINT=olmo3.1-32b-instruct
export CUBLAS_WORKSPACE_CONFIG=:4096:8
WORK=/workspace
REPO="$WORK/introspective-correlates"
PY="$WORK/venv/bin/python"
MODEL="$WORK/olmo-3.1-32b-instruct"
START_MARGIN=3600  # seconds to the fuse needed before a preflight: load, preflight, the launcher's 2,700 s rule
cd "$REPO"

remaining() {
  "$PY" -c 'import sys, datetime as d
f = d.datetime.fromisoformat(sys.argv[1].replace("Z", "+00:00"))
print(int((f - d.datetime.now(d.timezone.utc)).total_seconds()))' "$FUSE"
}

names() {
  "$PY" -B -c 'import sys
sys.path[:0] = ["pilot/screen_olmo", "pilot/report_redesign", "pilot/graded_contrast", "pilot/screen", "pilot"]
m = __import__(sys.argv[1])
print(m.ATTEMPTS[0].as_posix(), m.ATTEMPTS[1].as_posix(), m.PREFLIGHT_NAME)' "$1"
}

skip() {
  printf '{"census": "%s", "reason": "%s", "utc": "%s"}\n' "$1" "$2" "$(date -u +%FT%TZ)" > "$WORK/skipped-$1.json"
  echo "skipped $1: $2"
}

run_census() {
  local census=$1 launcher=$2 adjudicator=$3 package=$4
  read -r A1 A2 PF <<< "$(names "$launcher")"
  if [ "$(remaining)" -lt "$START_MARGIN" ]; then skip "$census" "less than $START_MARGIN s to the fuse"; return; fi
  if ! "$PY" -B pilot/screen_olmo/cuda_preflight.py "$MODEL" "$WORK/$PF"; then skip "$census" "CUDA preflight failed"; return; fi
  "$PY" -B "pilot/$package/$launcher.py" "$A1" "$MODEL" "$FUSE" || true
  if [ -f "$A1-exit.json" ] && grep -q '"exit_code": 75,' "$A1-exit.json"; then
    "$PY" -B "pilot/$package/$launcher.py" "$A2" "$MODEL" "$FUSE" || true
  fi
  if "$PY" -B "pilot/$package/$adjudicator.py" "$A1" "$MODEL" > "$WORK/adjudication-$census.json" 2> "$WORK/adjudication-$census.err"; then
    echo "adjudicated $census"
  else
    mv "$WORK/adjudication-$census.json" "$WORK/adjudication-$census.failed"
    echo "adjudication of $census failed"
  fi
}

echo "session start $(date -u +%FT%TZ), $(remaining) s to the fuse"
run_census graded launch_graded adjudicate_graded graded_contrast
run_census v1 launch_pod adjudicate_pod screen_olmo
run_census redesign launch_redesign adjudicate_redesign report_redesign
"$PY" -B pilot/olmo32_screen/decide_olmo32.py "$WORK" > "$WORK/decision-onpod.json" 2> "$WORK/decision-onpod.err" \
  && echo "decision written" || echo "decision failed: see decision-onpod.err"
echo "session end $(date -u +%FT%TZ)"
