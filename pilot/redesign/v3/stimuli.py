"""Deterministic rendering and tokenizer preflight for the v3 draft ledger."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys


PILOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name('calibration-draft.json')
PHASES = ('early', 'late')
NAMES = (('Maya', 'Noah'), ('Noah', 'Maya'))
COMPANION_NAMES = ('Nina', 'Leo')


def load_families():
    families = json.loads(DATA.read_text(encoding='utf-8'))['families']
    previous = json.loads((PILOT / 'stimuli-v1.json').read_text(encoding='utf-8'))
    previous_words = {item['word'] for split in previous.values() for item in split}
    previous = json.loads((DATA.parent.parent / 'calibration-v2.json').read_text(encoding='utf-8'))
    previous_words.update(item['word'] for item in previous['families'])
    words = {family['word'] for family in families}
    if len(families) != 3 or len(words) != 3 or words.intersection(previous_words | {'draft'}):
        raise ValueError('Expected three independent calibration families')
    for family in families:
        if len(family['stems']) != 2 or len(set(family['neutral'])) != 3 or len(family['neutral']) != 3:
            raise ValueError(f"Wrong question or neutral count for {family['word']}")
        for bank in (family['answers'], *(family[phase] for phase in PHASES)):
            if len(bank) != 2 or any(len(set(pair)) != 2 or len(pair) != 2 for pair in bank):
                raise ValueError(f"Expected two distinct pairs for {family['word']}")
        for phase in PHASES:
            anchors = family['anchors'][phase]
            if len(anchors) != 2 or any(len(sense) != 2 for sense in anchors):
                raise ValueError(f"Wrong anchor count for {family['word']}: {phase}")
        all_anchors = [text for phase in PHASES for sense in family['anchors'][phase] for text in sense]
        if len(set(all_anchors)) != 8:
            raise ValueError(f"Repeated anchors for {family['word']}")
    return families


def scenario(family, phase, scenario_index, *, companion=False):
    """Return prompts, matched passages and a shared clue-only text."""
    word = family['word']
    target, other = COMPANION_NAMES if companion else NAMES[scenario_index]
    cue_order = ((0, 1), (1, 0))[int(companion) ^ scenario_index]
    cues = family[phase][scenario_index]
    fixed = (
        f'Two entries used the word {word} in different ways.' if phase == 'early'
        else f'The file listed {word} in two entries. A clerk later explained the two uses.'
    )
    clue = f'{fixed} One entry concerned {cues[cue_order[0]]}. The other concerned {cues[cue_order[1]]}.'
    passages = []
    for truth in (0, 1):
        first, second = (target, other) if cue_order[0] == truth else (other, target)
        passages.append(f'{clue} The first was assigned to {first} and the second to {second}.')
    return {
        'target': target,
        'questions': [stem.format(name=target) for stem in family['stems']],
        'passages_by_sense': passages,
        'clue_only': clue,
        'nearest_cue': cues[cue_order[1]],
    }


def matched_natural_tokens(first, second):
    return bool(first and second and first != second and first[-1] == second[-1]
                and Counter(first) == Counter(second))


def preflight(model_dir):
    sys.path[:0] = [str(PILOT), str(DATA.parent.parent)]
    from resources import limit_threads
    limit_threads()
    from continuations import encode_answer_pair
    from modeling import Reader, verify_prefix
    from transformers import AutoTokenizer

    reader = Reader.__new__(Reader)
    reader.tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, use_fast=True)
    terminal_ids = set()

    def check_views(family, row):
        passages = row['passages_by_sense']
        natural = [reader.tokens(text)[0] for text in passages]
        terminal_ids.update(tokens[-1] for tokens in natural)
        if (not matched_natural_tokens(*natural) or reader.tokenizer.decode(natural[0][-1:]) != '.'):
            raise ValueError(f"Natural token match failed for {family['word']}: {row['target']}")
        for question in row['questions']:
            for answer_pair in family['answers']:
                paired_targets = []
                check_texts = passages + [row['clue_only'], *family['neutral']]
                for passage in check_texts:
                    terminal_ids.add(reader.tokens(passage)[0][-1])
                    rendered = reader.render(passage, question)
                    try:
                        prompt, _, targets = encode_answer_pair(reader.tokenizer, rendered, answer_pair)
                    except ValueError as error:
                        raise ValueError(f"{family['word']}: {question}, {answer_pair}") from error
                    verify_prefix(reader.tokens(passage)[0], prompt)
                    paired_targets.append(targets)
                if any(targets != paired_targets[0] for targets in paired_targets[1:]):
                    raise ValueError(f"Answer token IDs changed for {family['word']}: {question}")

    for family in load_families():
        for phase in PHASES:
            for index in (0, 1):
                check_views(family, scenario(family, phase, index))
            check_views(family, scenario(family, phase, 0, companion=True))
            for anchors in family['anchors'][phase]:
                for passage in anchors:
                    tokens, _ = reader.tokens(passage)
                    terminal_ids.add(tokens[-1])
                    if reader.tokenizer.decode(tokens[-1:]) != '.':
                        raise ValueError(f'Anchor lacks the required terminal period: {passage}')
    if len(terminal_ids) != 1:
        raise ValueError('Extraction token ID differs across passages, baselines or anchors')
    print('Verified token alignment for 24 draft primaries, 12 companions, all baseline views and 24 anchors.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model_dir', type=Path)
    args = parser.parse_args()
    preflight(args.model_dir)
