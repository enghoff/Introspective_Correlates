#!/usr/bin/env bash
# One Phase 2 attempt (addendum v2, docs/sprint-phase2-v2.md, on v1 revision 4) on a pod prepared by pilot/sprint/setup_sprint_pod.sh,
# at the frozen commit given as the first argument, into a new attempt directory given as the second.
# The attempt directory holds this script's provenance (commit.txt, gpu.csv, pip-freeze.txt), step records (steps.tsv)
# and step logs; the session's scientific outputs go to <attempt>/session, which phase2.py creates and refuses to reuse.
# Every command's exit code is recorded in steps.tsv. A failed step does not stop the later ones, so that diagnostics,
# the on-pod adjudication and SHA256SUMS are still written, and the script then exits non-zero. The authoritative
# adjudication is the off-pod rerun of adjudicate.py on the copied attempt directory.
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
mkdir -p "$OUT" || exit 2
printf "step\texit\tstart_utc\tend_utc\tseconds\n" > "$OUT/steps.tsv" || exit 2
FAILED=0

# run <name> <output file> <command...>: the command's stdout and stderr go to <output file> in the attempt directory
run() {
  local name="$1" file="$2"; shift 2
  local start t0 rc
  start=$(date -u +%FT%TZ); t0=$(date +%s)
  echo "== $name $start"
  if [ "$file" = "$name.log" ]; then "$@" > "$OUT/$file" 2>&1; else "$@" > "$OUT/$file" 2> "$OUT/$name.err"; fi
  rc=$?
  printf "%s\t%s\t%s\t%s\t%s\n" "$name" "$rc" "$start" "$(date -u +%FT%TZ)" "$(( $(date +%s) - t0 ))" >> "$OUT/steps.tsv"
  echo "== $name exit $rc"
  [ "$rc" -eq 0 ] || FAILED=1
}

run commit commit.txt git rev-parse HEAD
run gpu gpu.csv nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
run pip pip-freeze.txt "$PY" -m pip freeze
run phase2 phase2.log "$PY" -B pilot/sprint/phase2/phase2.py "$MODEL" "$MATERIAL" "$OUT/session"
tail -n 40 "$OUT/phase2.log"
run adjudicate-onpod adjudicate-onpod.log "$PY" -B pilot/sprint/phase2/adjudicate.py "$OUT" "$MATERIAL" --frozen "$FROZEN" --onpod
tail -n 40 "$OUT/adjudicate-onpod.log"
test -z "$(git status --porcelain)" || { echo "WARNING: tree dirty after the session"; FAILED=1; }
(cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS) || FAILED=1
echo "== attempt done $(date -u +%FT%TZ) failed=$FAILED"
exit "$FAILED"
