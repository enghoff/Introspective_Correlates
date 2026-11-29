"""One finite, read-only Windows headroom check; never launches a model."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'pilot'))
from resources import ResourceGuard

THRESHOLD=int(8.5*1024**3)


def check(output):
    if output.exists(): raise ValueError('Preserve previous headroom record')
    probe=ResourceGuard(); samples=[]; start=time.monotonic()
    started=datetime.now(timezone.utc).isoformat()
    for index in range(61):
        if index: time.sleep(.5)
        free,_rss,_private=probe.measure()
        samples.append(dict(elapsed_seconds=time.monotonic()-start,available_physical_bytes=free))
    deltas=[b['elapsed_seconds']-a['elapsed_seconds'] for a,b in zip(samples,samples[1:])]
    complete=(len(samples)==61 and samples[-1]['elapsed_seconds']-samples[0]['elapsed_seconds']>=30
              and all(.45<=x<=.75 for x in deltas))
    result=dict(scope='one finite system-headroom check; no model launched',started_utc=started,
                ended_utc=datetime.now(timezone.utc).isoformat(),threshold_bytes=THRESHOLD,
                complete_window=complete,ready=complete and all(x['available_physical_bytes']>=THRESHOLD for x in samples),
                minimum_free_bytes=min(x['available_physical_bytes'] for x in samples),
                maximum_free_bytes=max(x['available_physical_bytes'] for x in samples),samples=samples,
                sources_sha256={x.relative_to(ROOT).as_posix():hashlib.sha256(x.read_bytes()).hexdigest()
                                for x in [Path(__file__).resolve(),ROOT/'pilot/resources.py',
                                          ROOT/'docs/history-priming-resource-disposition.md']})
    with output.open('x',encoding='utf-8') as stream: stream.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='samples'},indent=2),flush=True)
    return 0 if result['ready'] else 78


if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: check_headroom.py NEW_OUTPUT.json')
    raise SystemExit(check(Path(sys.argv[1])))
