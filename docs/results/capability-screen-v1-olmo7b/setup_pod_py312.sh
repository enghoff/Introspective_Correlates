#!/usr/bin/env bash
# Deviation from the frozen setup_pod.sh (logged): the pod image ships Python 3.11, but the frozen pin numpy==2.5.5
# needs Python >= 3.12. Build the venv on a uv-managed CPython 3.12.10 (the local test interpreter) instead of the
# image's python3; every package pin and every other step is unchanged. The repository was already cloned and
# checked out by the frozen script before it failed; that checkout is re-verified here.
set -euo pipefail
COMMIT="$1"
WORK=/workspace
MODEL="$WORK/olmo-3-7b-instruct"
REVISION=6e5971d9eba42665f5bd5a0fcf047f299ce1dccc

test "$(git -C "$WORK/introspective-correlates" rev-parse HEAD)" = "$COMMIT"
test -z "$(git -C "$WORK/introspective-correlates" status --porcelain)"

rm -rf "$WORK/venv"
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
