#!/usr/bin/env bash
# One Phase 1 exploration session (docs/sprint-probe-first-v1.md) on a pod prepared by setup_sprint_pod.sh.
# Steps, in order, each with its own ledger and console log in OUT, and its exit status and timing in steps.tsv:
#   1. readout calibration on the 16 development-screen families (pilot/sprint/phase1-material-v1.json);
#   2. readout calibration on the earlier P4 stimuli (pilot/stimuli-v1.json; already exposed, outside the registry);
#   3. the history sweep on the 16 development-screen families (default configurations);
#   4. the self-generated-answer side test on the 16 development-screen families.
# A failed step is recorded and the next step still runs; nothing is retried. Exploration only: every output is kept.
# Usage (from the repository root): nohup bash pilot/sprint/run_phase1.sh /workspace/sprint-s1 > /workspace/sprint-s1.console 2>&1 &
set -uo pipefail
OUT="$1"
PY="${PY:-/workspace/venv/bin/python}"
MODEL="${MODEL:-/workspace/olmo-3.1-32b-instruct}"
P1=pilot/sprint/phase1-material-v1.json
export IC_OLMO_CHECKPOINT=olmo3.1-32b-instruct CUBLAS_WORKSPACE_CONFIG=:4096:8
mkdir -p "$OUT"
test -z "$(git status --porcelain)" || { echo "dirty tree"; exit 2; }
git rev-parse HEAD > "$OUT/commit.txt"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv > "$OUT/gpu.csv"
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
  tail -n 30 "$OUT/$name.log"
}

step calibrate-phase1 pilot/sprint/calibrate_readouts.py "$MODEL" "$P1" "$OUT/calibrate-phase1.jsonl" --split development_screen
step calibrate-p4 pilot/sprint/calibrate_readouts.py "$MODEL" pilot/stimuli-v1.json "$OUT/calibrate-p4.jsonl"
step sweep pilot/sprint/explore_histories.py "$MODEL" "$P1" "$OUT/sweep.jsonl" --split development_screen
step side pilot/sprint/side_generated.py "$MODEL" "$P1" "$OUT/side.jsonl"
test -z "$(git status --porcelain)" || echo "WARNING: tree dirty after the session"
(cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
echo "== session done $(date -u +%FT%TZ)"
