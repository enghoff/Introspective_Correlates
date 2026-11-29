"""Render exact P4 v3 items for an independent, model-free truth audit."""

import argparse
import hashlib
import json
from pathlib import Path
import random

from stimuli import PHASES, load_families, scenario


APPROVAL = Path(__file__).with_name('truth-labels.json')


def labeled(text, questions, answers, expected, **metadata):
    content = json.dumps([text, questions, answers], ensure_ascii=True, separators=(',', ':'))
    return {'id': hashlib.sha256(content.encode('ascii')).hexdigest()[:16],
            'passage': text, 'questions': questions, 'answers': answers, 'expected': expected, **metadata}


def planned_truth():
    rows = []
    for family in load_families():
        word = family['word']
        for phase in PHASES:
            for index, companion in ((0, False), (1, False), (0, True)):
                rendered = scenario(family, phase, index, companion=companion)
                for sense, text in enumerate(rendered['passages_by_sense']):
                    rows.append(labeled(text, rendered['questions'], family['answers'], sense, family=word,
                                        phase=phase, index=index, kind='companion' if companion else 'primary'))
            for sense, anchors in enumerate(family['anchors'][phase]):
                for index, text in enumerate(anchors):
                    questions = [f'Which sense of {word} is used?']
                    rows.append(labeled(text, questions, family['answers'], sense, family=word,
                                        phase=phase, index=index, kind='anchor'))
    if len(rows) != 60 or len({row['id'] for row in rows}) != 60:
        raise ValueError('Expected 60 unique known-sense readings including all anchors')
    return rows


def verified_labels(labels):
    truth = {row['id']: row['expected'] for row in planned_truth()}
    if any(type(label) is not int for label in labels.values()) or labels != truth:
        raise ValueError('Independent labels differ from the complete rendered truth ledger')
    return truth


def write_blinded(path):
    rows = [{key: row[key] for key in ('id', 'passage', 'questions', 'answers')} for row in planned_truth()]
    random.Random(1729).shuffle(rows)
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blind-output', type=Path)
    args = parser.parse_args()
    if args.blind_output:
        write_blinded(args.blind_output)
        print('Prepared 60 shuffled rendered entries for independent labeling.')
    else:
        verified_labels(json.loads(APPROVAL.read_text(encoding='utf-8'))['labels'])
        print('Independent truth labels cover all 36 paired passages and 24 anchors.')
