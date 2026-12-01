#!/usr/bin/env bash
# Prepare a rented single-GPU Linux pod for the graded explicit-history report contrast v1 (docs/graded-contrast-v1.md).
# The procedure that ran the 7B screen (docs/results/capability-screen-v1-olmo7b/setup_pod_py312.sh): a venv on
# uv-managed CPython 3.12.10 with unchanged pins. No credentials are used or stored: the repository arrives as a git
# bundle of the frozen commit and the model is public (Apache-2.0, not gated).
# Usage: bash setup_pod.sh /workspace/repo.bundle <frozen-commit>
set -euo pipefail
BUNDLE="$1"; COMMIT="$2"
WORK=/workspace
MODEL="$WORK/olmo-3-7b-instruct"
REVISION=6e5971d9eba42665f5bd5a0fcf047f299ce1dccc

git clone --quiet "$BUNDLE" "$WORK/introspective-correlates"
git -C "$WORK/introspective-correlates" checkout --quiet "$COMMIT"
test "$(git -C "$WORK/introspective-correlates" rev-parse HEAD)" = "$COMMIT"
test -z "$(git -C "$WORK/introspective-correlates" status --porcelain)"

python3 -m pip install --quiet uv
python3 -m uv python install 3.12.10
python3 -m uv venv --seed --python 3.12.10 "$WORK/venv"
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
"$WORK/venv/bin/python" -c "import sys, torch; print(sys.version); print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
"$WORK/venv/bin/pip" freeze > "$WORK/pod-pip-freeze.txt"
test -z "$(git -C "$WORK/introspective-correlates" status --porcelain)"
echo "pod ready at commit $COMMIT"
