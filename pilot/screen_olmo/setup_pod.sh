#!/usr/bin/env bash
# Prepare a rented single-GPU Linux pod for capability screen v1-olmo. No credentials are used or stored:
# the repository arrives as a git bundle of the frozen commit and the model is public (Apache-2.0, not gated).
# Usage: bash setup_pod.sh /workspace/repo.bundle <frozen-commit>
set -euo pipefail
BUNDLE="$1"; COMMIT="$2"
WORK=/workspace
MODEL="$WORK/olmo-3-7b-instruct"
REVISION=6e5971d9eba42665f5bd5a0fcf047f299ce1dccc

git clone --quiet "$BUNDLE" "$WORK/introspective-correlates"
git -C "$WORK/introspective-correlates" checkout --quiet "$COMMIT"
test -z "$(git -C "$WORK/introspective-correlates" status --porcelain)"

python3 -m venv "$WORK/venv"
"$WORK/venv/bin/pip" install --quiet "torch==2.6.0" --index-url https://download.pytorch.org/whl/cu124
"$WORK/venv/bin/pip" install --quiet -r "$WORK/introspective-correlates/pilot/screen_olmo/requirements-pod.txt"

"$WORK/venv/bin/python" - "$MODEL" "$REVISION" <<'PY'
import sys
from huggingface_hub import snapshot_download
sys.path.insert(0, "/workspace/introspective-correlates/pilot/screen_olmo")
from olmo_profile import SPEC
snapshot_download(SPEC["model"], revision=sys.argv[2], local_dir=sys.argv[1], allow_patterns=list(SPEC["files"]))
PY

cd "$WORK/introspective-correlates"
"$WORK/venv/bin/python" -B - "$MODEL" <<'PY'
import sys
sys.path[:0] = ["pilot/screen_olmo", "pilot/screen", "pilot"]
import run_screen_olmo
print(run_screen_olmo.model_files(sys.argv[1], require_weights=True))
PY
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
"$WORK/venv/bin/pip" freeze > "$WORK/pod-pip-freeze.txt"
echo "pod ready at commit $COMMIT"
