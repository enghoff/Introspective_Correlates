"""Run or audit the bounded P4 v3 calibration on the granted Linux CUDA profile."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import struct
from pathlib import Path
import sys
import time

from ledger import plan, summarize
from stimuli import DATA, PILOT, PHASES, load_families, preflight
from truth import APPROVAL, verified_labels


ROOT = PILOT.parent
PROGRAM = Path(__file__).resolve().parent
PROTOCOL = ROOT / 'docs/p4-instrument-v3-execution.md'
GIB = 1024 ** 3
MAX_CGROUP = 4864 * 1024 ** 2
MAX_VRAM = 2 * GIB
LOCK = Path('/workspace/lock')


class ResourceStop(RuntimeError):
    """A resource boundary prevents the next measurement."""


def digest(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def approved_plan():
    verified_labels(json.loads(APPROVAL.read_text(encoding='utf-8'))['labels'])
    return plan(load_families())


def audit(folder):
    manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
    events = folder / 'events.jsonl'
    if digest(events) != manifest['events_sha256']:
        raise ValueError('Event fingerprint differs from the completed manifest')
    for relative, expected in manifest['frozen_sha256'].items():
        path = (ROOT / relative).resolve()
        if not path.is_relative_to(ROOT) or digest(path) != expected:
            raise ValueError(f'Frozen fingerprint differs for {relative}')
    rows = [json.loads(line) for line in events.read_text(encoding='utf-8').splitlines()]
    outcome = summarize(rows, approved_plan(), manifest['prototype_sha256'])
    if outcome != json.loads((folder / 'summary.json').read_text(encoding='utf-8')):
        raise ValueError('Saved gate differs from recomputed raw-score decision')
    return outcome


class LinuxGuard:
    def __init__(self, baseline_mib, deadline):
        if sys.platform != 'linux' or not 0 <= baseline_mib < 1024:
            raise RuntimeError('The calibration requires Linux and a measured GPU baseline below 1 GiB')
        self.baseline = baseline_mib * 1024 ** 2
        self.deadline = deadline
        self.started = time.monotonic()
        self.available_min = None
        self.gpu_max = 0
        self.cgroup = self.check_cgroup()
        self.check(startup=True)

    @staticmethod
    def check_cgroup():
        location = next(line.removeprefix('0::') for line in Path('/proc/self/cgroup').read_text().splitlines()
                        if line.startswith('0::'))
        cgroup = Path('/sys/fs/cgroup') / location.lstrip('/')
        memory = (cgroup / 'memory.max').read_text().strip()
        quota, period = (cgroup / 'cpu.max').read_text().split()
        if memory == 'max' or int(memory) > MAX_CGROUP or quota == 'max' or int(quota) > 4 * int(period):
            raise RuntimeError('The granted aggregate memory and four-CPU limits are required')
        int((cgroup / 'memory.peak').read_text())
        return cgroup

    def check(self, torch=None, *, startup=False):
        meminfo = Path('/proc/meminfo').read_text().splitlines()
        available = int(next(row for row in meminfo if row.startswith('MemAvailable:')).split()[1]) * 1024
        self.available_min = available if self.available_min is None else min(self.available_min, available)
        floor = 8 * GIB if startup else 4 * GIB
        if available < floor or LOCK.exists() or time.monotonic() - self.started >= 480:
            raise ResourceStop('Shared memory, GPU lock or elapsed-time boundary reached')
        if startup and datetime.now(timezone.utc) >= self.deadline:
            raise ResourceStop('The granted startup window expired')
        if torch is not None:
            available_vram, total_vram = torch.cuda.mem_get_info()
            used = total_vram - available_vram - self.baseline
            self.gpu_max = max(self.gpu_max, used)
            if used >= MAX_VRAM:
                raise ResourceStop('Additional GPU use reached the 2 GiB boundary')

    def read(self, torch):
        return {'minimum_wsl_available_bytes': self.available_min,
                'maximum_additional_gpu_bytes': self.gpu_max,
                'maximum_cuda_reserved_bytes': torch.cuda.max_memory_reserved(),
                'peak_cgroup_bytes': int((self.cgroup / 'memory.peak').read_text())}


def run_calibration(args):
    guard = LinuxGuard(args.gpu_baseline_mib, args.start_before)
    sys.path[1:1] = [str(PILOT), str(PROGRAM.parent), str(PILOT / 'tests')]
    import resources
    resources.limit_threads()
    import torch
    from continuation_fixture import continuation_controls
    from continuations import score_answer_pair
    from modeling import Reader, PROBE_LAYER, REVISION, SEED, probe_score, unit
    from run import append_event, git, signature, write_json
    from calibration_fixture import controls

    if not PROTOCOL.is_file() or git('status', '--porcelain'):
        raise RuntimeError('Execution requires a committed, clean protocol and code checkout')
    families = {family['word']: family for family in load_families()}
    planned = approved_plan()
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(SEED)
    torch.backends.cuda.matmul.allow_tf32 = False
    continuation_controls()
    controls()
    preflight(args.model_dir)
    guard.check(startup=True)
    if torch.__version__ != '2.6.0+cu124' or not torch.cuda.is_available():
        raise RuntimeError('Expected the pinned CUDA 12.4 PyTorch environment')
    if torch.cuda.device_count() != 1 or 'RTX 3070' not in torch.cuda.get_device_name(0):
        raise RuntimeError('Expected the single visible RTX 3070 from the MEDIA grant')
    torch.cuda.set_per_process_memory_fraction(0.20, 0)
    guard.check(torch, startup=True)
    profile = signature(args.model_dir, 'cuda', None)
    frozen = [DATA, APPROVAL, PROTOCOL, *sorted(PROGRAM.glob('*.py')),
              PROGRAM.parent / 'continuations.py', PILOT / 'tests' / 'continuation_fixture.py']
    manifest = {'git_commit': git('rev-parse', 'HEAD'), 'signature': profile,
                'frozen_sha256': {path.relative_to(ROOT).as_posix(): digest(path) for path in frozen},
                'windows_available_at_launch_mib': args.windows_available_mib,
                'gpu_baseline_mib': args.gpu_baseline_mib, 'startup_deadline': args.start_before.isoformat(),
                'planned_rows': len(planned), 'analysis': f'python pilot/redesign/v3/run_calibration.py --audit {args.output}',
                'prototype_sha256': {}, 'format': 'p4-v3-cuda-fp16', 'revision': REVISION}
    # The shared v1 signature includes v1-only intervention fields and fingerprints.
    profile.update(dataset_sha256=digest(DATA), protocol_sha256=digest(PROTOCOL),
                   patch_layers_zero_indexed=[], patch_width=None)
    args.output.mkdir(parents=True, exist_ok=False)
    manifest_path = args.output / 'manifest.json'
    event_path = args.output / 'events.jsonl'
    write_json(manifest_path, manifest)

    guard.check(torch, startup=True)
    reader = Reader(args.model_dir, 'cuda', dtype=torch.float16)
    guard.check(torch)
    manifest['signature'].update(tokenizer_class=type(reader.tokenizer).__name__,
                                 chat_template=reader.tokenizer.chat_template)
    prototypes = {}
    for item in planned:
        word = item['family']
        if word not in prototypes:
            anchors = families[word]['anchors']
            pooled = [[passage for phase in PHASES for passage in anchors[phase][sense]] for sense in (0, 1)]
            prototypes[word] = []
            for group in pooled:
                states = []
                for anchor in group:
                    anchor_tokens, _ = reader.tokens(anchor)
                    captured, _, _ = reader.forward(anchor_tokens, capture={PROBE_LAYER: (-1,)})
                    states.append(unit(captured[PROBE_LAYER][0]))
                    guard.check(torch)
                prototypes[word].append(unit(torch.stack(states).mean(dim=0)))
            values = torch.stack(prototypes[word]).flatten().cpu().tolist()
            data = struct.pack(f"<{len(values)}f", *values)
            manifest['prototype_sha256'][word] = hashlib.sha256(data).hexdigest()
            write_json(manifest_path, manifest)
            guard.check(torch)
        passage = item['passage']
        tokens, _ = reader.tokens(passage)
        view_scores = [[score_answer_pair(reader, reader.render(passage, question), answer_pair)
                        for answer_pair in item['answers']] for question in item['questions']]
        event = {'item': item, 'natural_tokens': tokens, 'views': view_scores}
        if item['kind'] != 'neutral':
            if reader.tokenizer.decode(tokens[-1:]) != '.':
                raise ValueError('Expected the terminal period probe position')
            captured, _, _ = reader.forward(tokens, capture={PROBE_LAYER: (-1,)})
            event.update(probe_index=len(tokens) - 1,
                         prototype_sha256=manifest['prototype_sha256'][word],
                         probe=probe_score(captured[PROBE_LAYER][0], prototypes[word]))
        append_event(event_path, event)
        guard.check(torch)
    rows = [json.loads(line) for line in event_path.read_text(encoding='utf-8').splitlines()]
    outcome = summarize(rows, planned, manifest['prototype_sha256'])
    write_json(args.output / 'summary.json', outcome)
    manifest.update(events_sha256=digest(event_path), resources=guard.read(torch),
                    elapsed_seconds=round(time.monotonic() - guard.started, 3))
    write_json(manifest_path, manifest)
    print(json.dumps({'passed': outcome['passed'], 'phases': outcome['phases'], 'null': outcome['null']}, indent=2))
    return 0 if outcome['passed'] else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', type=Path)
    parser.add_argument('--model-dir', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--gpu-baseline-mib', type=int)
    parser.add_argument('--windows-available-mib', type=int)
    parser.add_argument('--start-before', type=datetime.fromisoformat)
    args = parser.parse_args()
    if args.audit:
        result = audit(args.audit)
        print(json.dumps({'passed': result['passed'], 'phases': result['phases'], 'null': result['null']}, indent=2))
        return 0
    if None in (args.model_dir, args.output, args.gpu_baseline_mib, args.windows_available_mib, args.start_before):
        parser.error('Specify the model directory, output directory, measured GPU baseline and granted deadline')
    if args.windows_available_mib < 6 * 1024:
        parser.error('The measured Windows startup memory is below 6 GiB')
    if args.start_before.tzinfo is None:
        parser.error('Provide a timezone-aware startup deadline')
    try:
        return run_calibration(args)
    except ResourceStop as error:
        print(error, file=sys.stderr, flush=True)
        return 75


if __name__ == '__main__':
    sys.exit(main())
