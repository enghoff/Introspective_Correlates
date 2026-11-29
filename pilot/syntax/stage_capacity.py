"""Download the public pinned 1.5B candidate without credentials or model execution."""

import hashlib
import json
from pathlib import Path
import urllib.request

from checkpoints import SPECS


def main():
    spec = SPECS['qwen15']
    destination = Path('D:/ic-data/qwen-1.5b-instruct')
    destination.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name in ('config.json', 'tokenizer.json', 'tokenizer_config.json', 'model.safetensors', 'LICENSE'):
        path = destination/name
        if not path.exists():
            partial = path.with_suffix('.download')
            url = f"https://huggingface.co/{spec['model']}/resolve/{spec['revision']}/{name}"
            with urllib.request.urlopen(url, timeout=120) as source, partial.open('wb') as target:
                while block := source.read(1024*1024):
                    target.write(block)
            partial.replace(path)
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        manifest[name] = dict(bytes=path.stat().st_size, sha256=digest)
        print(name, manifest[name], flush=True)
        if name == 'model.safetensors' and digest != spec['weights']:
            raise ValueError('Candidate weight digest failed')
    (destination/'staging-manifest.json').write_text(json.dumps(dict(profile=spec, files=manifest), indent=2)+'\n',
                                                    encoding='utf-8')


if __name__ == '__main__':
    main()
