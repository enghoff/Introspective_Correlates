#!/usr/bin/env bash
# One Phase 2 session (docs/sprint-phase2-v1.md) on a pod prepared by pilot/sprint/setup_sprint_pod.sh, at the frozen
# commit given as the first argument. Runs phase2.py (screen, exploration and selection, validation), then the on-pod
# adjudication, then SHA256SUMS. The authoritative adjudication is the off-pod rerun of adjudicate.py on the copied
# session directory.
# Usage (from the repository root):
#   nohup bash pilot/sprint/phase2/run_phase2.sh <frozen commit> /workspace/sprint-s2 > /workspace/sprint-s2.console 2>&1 &
set -uo pipefail
FROZEN="$1"
OUT="$2"
PY="${PY:-/workspace/venv/bin/python}"
MODEL="${MODEL:-/workspace/olmo-3.1-32b-instruct}"
MATERIAL=pilot/sprint/phase2/phase2-material-v1.json
export IC_OLMO_CHECKPOINT=olmo3.1-32b-instruct CUBLAS_WORKSPACE_CONFIG=:4096:8
test -z "$(git status --porcelain)" || { echo "dirty tree"; exit 2; }
test "$(git rev-parse HEAD)" = "$(git rev-parse "$FROZEN^{commit}")" || { echo "HEAD is not the frozen commit"; exit 2; }
mkdir -p "$OUT"
git rev-parse HEAD > "$OUT/commit.txt"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv > "$OUT/gpu.csv"
"$PY" -m pip freeze > "$OUT/pip-freeze.txt"
printf "step\texit\tstart_utc\tend_utc\tseconds\n" > "$OUT/steps.tsv"

step() {
  local name="$1"; shift
  local start end t0 rc
  start=$(date -u +%FT%TZ); t0=$(date +%s)
  echo "== $name $start"
  "$PY" -B "$@" > "$OUT/$name.log" 2>&1
  rc=$?
  end=$(date -u +%FT%TZ)
  printf "%s\t%s\t%s\t%s\t%s\n" "$name" "$rc" "$start" "$end" "$(( $(date +%s) - t0 ))" >> "$OUT/steps.tsv"
  echo "== $name exit $rc $end"
  tail -n 40 "$OUT/$name.log"
}

step phase2 pilot/sprint/phase2/phase2.py "$MODEL" "$MATERIAL" "$OUT"
step adjudicate-onpod pilot/sprint/phase2/adjudicate.py "$OUT" "$MATERIAL" adjudication-onpod.json
test -z "$(git status --porcelain)" || echo "WARNING: tree dirty after the session"
(cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
echo "== session done $(date -u +%FT%TZ)"
