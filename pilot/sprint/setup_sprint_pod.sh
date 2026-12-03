#!/usr/bin/env bash
# Prepare a probe-first sprint session (docs/sprint-probe-first-v1.md) on a pod whose network volume, mounted at
# /workspace, may already hold the 32B screen's venv and the pinned OLMo 3.1 32B weights.
# - The repository is brought to the given commit from a git bundle (cloned if absent, otherwise fetched); the tree
#   must be clean.
# - The uv-managed CPython 3.12.10 behind /workspace/venv lives on the container disk, which a new pod lacks; it is
#   reinstalled at the same path, and the venv is rebuilt with the screen's pins only if it then fails to import.
# - The weights are downloaded only if absent, and every pinned file is verified by digest either way.
# No credentials are used or stored: the repository arrives as a bundle and the model is public (Apache-2.0).
# Usage: bash setup_sprint_pod.sh /workspace/repo.bundle <full 40-character commit>
set -euo pipefail
BUNDLE="$1"; COMMIT="$2"
WORK=/workspace
REPO="$WORK/introspective-correlates"
MODEL="$WORK/olmo-3.1-32b-instruct"
export IC_OLMO_CHECKPOINT=olmo3.1-32b-instruct

test "${#COMMIT}" -eq 40
if [ -d "$REPO/.git" ]; then
  git -C "$REPO" fetch --quiet "$BUNDLE" "+refs/heads/*:refs/remotes/bundle/*"
else
  git clone --quiet "$BUNDLE" "$REPO"
fi
git -C "$REPO" checkout --quiet --detach "$COMMIT"
test "$(git -C "$REPO" rev-parse HEAD)" = "$COMMIT"
test -z "$(git -C "$REPO" status --porcelain)"

python3 -m pip install --quiet uv
python3 -m uv python install 3.12.10
if ! "$WORK/venv/bin/python" -c "import torch, transformers, safetensors" 2>/dev/null; then
  echo "rebuilding $WORK/venv"
  rm -rf "$WORK/venv"
  python3 -m uv venv --seed --python 3.12.10 "$WORK/venv"
  "$WORK/venv/bin/pip" install --quiet "torch==2.6.0" --index-url https://download.pytorch.org/whl/cu124
  "$WORK/venv/bin/pip" install --quiet -r "$REPO/pilot/screen_olmo/requirements-pod.txt"
fi

cd "$REPO"
if [ ! -d "$MODEL" ]; then
  "$WORK/venv/bin/python" - "$MODEL" <<'PY'
import sys
from huggingface_hub import snapshot_download
sys.path.insert(0, "pilot/screen_olmo")
from olmo_profile import CHECKPOINT, SPEC
assert CHECKPOINT == "olmo3.1-32b-instruct", CHECKPOINT
snapshot_download(SPEC["model"], revision=SPEC["revision"], local_dir=sys.argv[1], allow_patterns=list(SPEC["files"]))
PY
fi
"$WORK/venv/bin/python" -B - "$MODEL" <<'PY'
import sys
sys.path[:0] = ["pilot/screen_olmo", "pilot/screen", "pilot"]
import run_screen_olmo
from olmo_profile import SPEC
print(SPEC["model"], SPEC["revision"])
print(run_screen_olmo.model_files(sys.argv[1], require_weights=True))
PY
"$WORK/venv/bin/python" -c "import sys, torch, transformers; print(sys.version); print(torch.__version__, torch.version.cuda, torch.cuda.is_available(), transformers.__version__)"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
df -h "$WORK"
"$WORK/venv/bin/pip" freeze > "$WORK/sprint-pip-freeze-$COMMIT.txt"
test -z "$(git -C "$REPO" status --porcelain)"
echo "sprint pod ready at commit $COMMIT"
