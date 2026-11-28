"""Check the pinned tokenizer on a development-only assignment swap."""

import argparse
from collections import Counter
from pathlib import Path
import sys


PILOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(PILOT), str(PILOT / "redesign")]

from resources import limit_threads

limit_threads()

from continuations import encode_answer_pair
from modeling import Reader, verify_prefix
from transformers import AutoTokenizer


def check(model_dir):
    reader = Reader.__new__(Reader)
    reader.tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True, use_fast=True)
    cue = (
        'The note used the word draft twice. One referred to an early version of a speech. '
        'The other referred to cold air entering a room. '
    )
    passages = [cue + f'The first was assigned to {a} and the second to {b}.'
                for a, b in [('Maya', 'Noah'), ('Noah', 'Maya')]]
    questions = ("What did Maya's draft refer to?", 'What kind of thing was the draft assigned to Maya?')
    phrasings = (('an early version of a speech', 'a cool current of indoor air'),
                 ('an unfinished copy of a talk', 'a moving stream of cold air'))
    natural_ids = [reader.tokens(passage)[0] for passage in passages]
    assert natural_ids[0] != natural_ids[1]
    assert Counter(natural_ids[0]) == Counter(natural_ids[1])
    assert [len(tokens) - 1 for tokens in natural_ids] == [57, 57]
    assert reader.tokenizer.decode(natural_ids[0][-1:]) == '.'
    assert natural_ids[0][-1] == natural_ids[1][-1]
    for question in questions:
        for pair in phrasings:
            paired_targets = []
            for passage, tokens in zip(passages, natural_ids, strict=True):
                prefix = reader.render(passage, question)
                prompt, _, targets = encode_answer_pair(reader.tokenizer, prefix, pair)
                verify_prefix(tokens, prompt)
                assert len(targets[0]) == len(targets[1]) == 6
                paired_targets.append(targets)
            assert paired_targets[0] == paired_targets[1]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model_dir', type=Path)
    args = parser.parse_args()
    check(args.model_dir)
    print('Assignment swap preserves the token multiset, extraction position and four matched answer views.')
