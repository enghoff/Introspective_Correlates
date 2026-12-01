#!/usr/bin/env bash
# Prepare a rented single-GPU (80 GB) Linux pod for the OLMo 3.1 32B screen (docs/olmo32-screen-v1.md).
# The 7B procedure (pilot/graded_contrast/setup_pod.sh) with the checkpoint selected by IC_OLMO_CHECKPOINT: a venv on
# uv-managed CPython 3.12.10 with unchanged pins, the pinned 32B files downloaded at their revision and verified.
# No credentials are used or stored: the repository arrives as a git bundle of the frozen commit and the model is
# public (Apache-2.0, not gated).
# Usage: bash setup_pod.sh /workspace/repo.bundle <frozen-commit, full 40-character hash>
set -euo pipefail
BUNDLE="$1"; COMMIT="$2"
WORK=/workspace
MODEL="$WORK/olmo-3.1-32b-instruct"
export IC_OLMO_CHECKPOINT=olmo3.1-32b-instruct

test "${#COMMIT}" -eq 40
git clone --quiet "$BUNDLE" "$WORK/introspective-correlates"
git -C "$WORK/introspective-correlates" checkout --quiet "$COMMIT"
test "$(git -C "$WORK/introspective-correlates" rev-parse HEAD)" = "$COMMIT"
test -z "$(git -C "$WORK/introspective-correlates" status --porcelain)"

python3 -m pip install --quiet uv
python3 -m uv python install 3.12.10
python3 -m uv venv --seed --python 3.12.10 "$WORK/venv"
"$WORK/venv/bin/pip" install --quiet "torch==2.6.0" --index-url https://download.pytorch.org/whl/cu124
"$WORK/venv/bin/pip" install --quiet -r "$WORK/introspective-correlates/pilot/screen_olmo/requirements-pod.txt"

"$WORK/venv/bin/python" - "$MODEL" <<'PY'
import sys
from huggingface_hub import snapshot_download
sys.path.insert(0, "/workspace/introspective-correlates/pilot/screen_olmo")
from olmo_profile import CHECKPOINT, SPEC
assert CHECKPOINT == "olmo3.1-32b-instruct", CHECKPOINT
snapshot_download(SPEC["model"], revision=SPEC["revision"], local_dir=sys.argv[1], allow_patterns=list(SPEC["files"]))
PY

cd "$WORK/introspective-correlates"
"$WORK/venv/bin/python" -B - "$MODEL" <<'PY'
import sys
sys.path[:0] = ["pilot/screen_olmo", "pilot/screen", "pilot"]
import run_screen_olmo
from olmo_profile import SPEC
print(SPEC["model"], SPEC["revision"])
print(run_screen_olmo.model_files(sys.argv[1], require_weights=True))
PY
"$WORK/venv/bin/python" -c "import sys, torch; print(sys.version); print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
df -h "$WORK"
"$WORK/venv/bin/pip" freeze > "$WORK/pod-pip-freeze.txt"
test -z "$(git -C "$WORK/introspective-correlates" status --porcelain)"
echo "pod ready at commit $COMMIT for $IC_OLMO_CHECKPOINT"
