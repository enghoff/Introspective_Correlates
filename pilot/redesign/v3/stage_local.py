"""Stage public pinned pilot files locally; never download code or use credentials."""

import hashlib
from pathlib import Path
import urllib.request

MODEL_DIR = Path('D:/ic-data/qwen-0.5b-instruct')
REVISION = '7ae557604adf67be50417f59c2c2f167def9a775'
EXPECTED = 'fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe'


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for name in ('config.json', 'tokenizer.json', 'tokenizer_config.json', 'model.safetensors', 'LICENSE'):
        path = MODEL_DIR / name
        if not path.exists():
            pending = path.with_suffix('.download')
            url = f'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/{REVISION}/{name}'
            with urllib.request.urlopen(url, timeout=120) as source, pending.open('wb') as target:
                while block := source.read(1024 * 1024):
                    target.write(block)
            pending.replace(path)
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        print(name, path.stat().st_size, digest, flush=True)
        if name == 'model.safetensors' and digest != EXPECTED:
            raise ValueError('Pinned weight digest mismatch')


if __name__ == '__main__':
    main()
