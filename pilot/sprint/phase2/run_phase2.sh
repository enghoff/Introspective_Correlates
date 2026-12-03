#!/usr/bin/env bash
# One Phase 2 attempt (docs/sprint-phase2-v1.md, revision 2) on a pod prepared by pilot/sprint/setup_sprint_pod.sh,
# at the frozen commit given as the first argument, into a new output directory (phase2.py refuses a non-empty one).
# Runs phase2.py (model verification, screen, exploration and selection, validation), then the on-pod adjudication,
# then SHA256SUMS over everything in the directory. A failed step is recorded in steps.tsv, later steps and the
# checksums still run so that diagnostics are kept, and the script exits non-zero. The authoritative adjudication is
# the off-pod rerun of adjudicate.py on the copied directory.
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
if [ -e "$OUT" ] && [ -n "$(ls -A "$OUT")" ]; then echo "$OUT is not empty"; exit 2; fi
mkdir -p "$OUT"
git rev-parse HEAD > "$OUT/commit.txt"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv > "$OUT/gpu.csv"
"$PY" -m pip freeze > "$OUT/pip-freeze.txt"
printf "step\texit\tstart_utc\tend_utc\tseconds\n" > "$OUT/steps.tsv"
FAILED=0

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
  [ "$rc" -eq 0 ] || FAILED=1
}

step phase2 pilot/sprint/phase2/phase2.py "$MODEL" "$MATERIAL" "$OUT"
step adjudicate-onpod pilot/sprint/phase2/adjudicate.py "$OUT" "$MATERIAL" --onpod
test -z "$(git status --porcelain)" || { echo "WARNING: tree dirty after the session"; FAILED=1; }
(cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS) || FAILED=1
echo "== session done $(date -u +%FT%TZ) failed=$FAILED"
exit "$FAILED"
