"""Masked natural histories (addendum v3, docs/sprint-phase2-v3.md).

The prefix is read after a context sentence, and every later token (the neutral sentence, the clue, the question and
the answer prompt) is masked from that sentence. The history the prefix carries therefore comes from a natural reading
of real context, while the text visible after the prefix is identical in every arm.

Sequence layout, the same length in every arm of a family:

    head | span of G tokens | tail

- head: the chat template up to and including "Passage:\\n".
- span: G - L pad tokens, then the L tokens of the arm's context sentence (none for clean). G is the largest token
  length of the family's four donor sentences and the null sentence, so positions never differ between arms.
- tail: " " + prefix [+ " " + NEUTRAL [+ " " + clue]], then any question and the template's end. The tail's tokens
  are checked to be identical whichever context precedes them.

Attention (a boolean matrix, True where a row may attend to a column; causal throughout):
- no row attends to a pad column, except the pad's own row (so that every row has a key);
- context columns are attended by the context's own rows and, in a "prefix" arm, by the prefix's rows only; in a
  "none" arm (the sham) by no later row;
- everything else is ordinary causal attention.

Arms, under the frozen names the pair rule uses (rules.ARMS):
- clean: an empty span (pads only);
- sham: the sense-0 donor of the configuration, masked from every later row including the prefix. Its tail computation
  must equal clean's exactly;
- norm: NULL_CONTEXT, visible to the prefix only (the known-null context; it replaces v2's norm-matched direction);
- push0 / push1: the configuration's sense-0 / sense-1 donor sentence, visible to the prefix only.

A configuration is {"kind": "masked_context", "donor": d}: arm push<s> uses family["donors"][s][d].
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import torch

from explore_histories import NEUTRAL, probe_layers
from harness import digest

NULL_CONTEXT = "It was a grey morning in the middle of the week."
MARKER = "Passage:\n"
SPANS = Path(__file__).resolve().parent / "masked-spans.json"


def expected_spans():
    """The frozen span length G of every material word, computed with the pinned tokenizer before any 32B masked
    reading, and the same for every prefix variant (review round 1, finding 4)."""
    return json.loads(SPANS.read_text(encoding="utf-8"))["spans"]


class Layout:
    """Token pieces of one rendered text: head, context tokens, tail, and the prefix's length in tail tokens."""

    def __init__(self, h, text, passage, context, prefix):
        if text.count(MARKER + passage) != 1:
            raise ValueError("the passage does not occur once in the rendered text")
        start = text.index(MARKER + passage) + len(MARKER)
        enc = h.tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
        ids, offsets = list(enc["input_ids"]), list(enc["offset_mapping"])
        if ids != h.ids(text):
            raise ValueError("token ids differ from the offset encoding")
        c_end = start + len(context)
        p_end = c_end + 1 + len(prefix)
        if passage[len(context):len(context) + 1 + len(prefix)] != " " + prefix:
            raise ValueError("the passage is not context + ' ' + prefix + ...")
        cs = [i for i, (s, _) in enumerate(offsets) if s == start]
        ce = [i for i, (_, e) in enumerate(offsets) if e == c_end]
        pe = [i for i, (_, e) in enumerate(offsets) if e == p_end]
        if len(cs) != 1 or len(ce) != 1 or len(pe) != 1:
            raise ValueError("the context or the prefix does not lie on token boundaries")
        cs, ce, pe = cs[0], ce[0] + 1, pe[0] + 1
        if not cs < ce < pe:
            raise ValueError("empty context or prefix")
        self.head, self.context, self.tail = ids[:cs], ids[cs:ce], ids[ce:]
        self.prefix_tokens = pe - ce


def layout(h, rest, context, prefix, question=None):
    """The Layout of passage context + ' ' + rest, rendered with the question prompt (None: the open user turn)."""
    passage = context + " " + rest
    return Layout(h, h.render(passage, question), passage, context, prefix)


def assemble(head, context, tail, prefix_tokens, span, mode, pad):
    """(ids, allowed) for one arm. context: the context's token ids (empty for clean); mode: 'prefix' or 'none'."""
    if len(context) > span:
        raise ValueError("context longer than the span")
    if mode not in ("prefix", "none"):
        raise ValueError(mode)
    ids = list(head) + [pad] * (span - len(context)) + list(context) + list(tail)
    n, h0 = len(ids), len(head)
    c0, t0 = h0 + span - len(context), h0 + span
    allowed = torch.tril(torch.ones((n, n), dtype=torch.bool))
    for i in range(h0, c0):  # pads: nobody attends to them, except each pad itself
        allowed[:, i] = False
        allowed[i, i] = True
    if context:
        visible_to = range(t0, t0 + prefix_tokens) if mode == "prefix" else range(0)
        for r in range(t0, n):
            if r not in visible_to:
                allowed[r, c0:t0] = False
    return ids, allowed


class Family:
    """One family's masked arms: contexts, span length and the pad token."""

    def __init__(self, h, family):
        self.h, self.family, self.prefix = h, family, family["prefix"]
        self.pad = h.tokenizer.pad_token_id if h.tokenizer.pad_token_id is not None else h.tokenizer.eos_token_id
        self.contexts = [d for group in family["donors"] for d in group] + [NULL_CONTEXT]
        probe = [layout(h, self.prefix, c, self.prefix) for c in self.contexts]
        self.span = max(len(p.context) for p in probe)
        if expected_spans().get(family["word"]) != self.span:
            raise ValueError("the span differs from the frozen table (masked-spans.json)")

    def pieces(self, rest, question):
        """Head, tail and prefix length for this reading, checked identical under every context; and each context's
        token ids, as tokenized in place."""
        views = [layout(self.h, rest, c, self.prefix, question) for c in self.contexts]
        first = views[0]
        if any(v.head != first.head or v.tail != first.tail or v.prefix_tokens != first.prefix_tokens for v in views):
            raise ValueError("the tokens around the context differ between contexts")
        return first, {c: v.context for c, v in zip(self.contexts, views)}

    def arm_sequence(self, arm, donor, rest, question, pieces=None):
        p, ctx = pieces or self.pieces(rest, question)
        if arm == "clean":
            context, mode = [], "prefix"
        elif arm == "sham":
            context, mode = ctx[self.family["donors"][0][donor]], "none"
        elif arm == "norm":
            context, mode = ctx[NULL_CONTEXT], "prefix"
        elif arm in ("push0", "push1"):
            context, mode = ctx[self.family["donors"][int(arm[-1])][donor]], "prefix"
        else:
            raise ValueError(arm)
        return assemble(p.head, context, p.tail, p.prefix_tokens, self.span, mode, self.pad)

    def read(self, arm, donor, rest, prototypes):
        """Probe scores at the reading's final token and both questions in both orders, as explore_histories.read."""
        h = self.h
        ids, allowed = self.arm_sequence(arm, donor, rest, None)
        captured, _ = h.forward(ids, capture={layer: (len(ids) - 1,) for layer in prototypes}, allowed=allowed)
        probes = {str(layer): h.probe(captured[layer][0], prototypes[layer]) for layer in prototypes}
        behaviour = []
        for question, first, second in self.family["questions"]:
            margins, masses = [], []
            for reverse in (False, True):
                a, b = (second, first) if reverse else (first, second)
                prompt = f"{question}\nA. {a}\nB. {b}\nAnswer with only A or B."
                # the answer labels follow the template's end, which every arm shares (Family.pieces checks the tail)
                _, labels = h.label_ids(h.render(self.contexts[0] + " " + rest, prompt))
                ids, allowed = self.arm_sequence(arm, donor, rest, prompt)
                _, scores = h.forward(ids, score=True, allowed=allowed)
                la, lb = float(scores[labels[0]]), float(scores[labels[1]])
                margins.append(lb - la if reverse else la - lb)
                masses.append(math.exp(la) + math.exp(lb))
            behaviour.append({"margin": sum(margins) / 2, "by_order": margins, "label_mass": min(masses)})
        return {"probe": probes, "behaviour": behaviour}


def family_rows(h, family, ledger, config_list, n_layers):
    """The five masked arms for every configuration, read on the bare prefix ("pre", descriptive), at the boundary
    prefix + NEUTRAL ("preN") and on prefix + NEUTRAL + clue c ("postN<c>"), as explore_histories.family_rows with
    bridge=True. Rows carry the same fields, plus the null context and the span length."""
    plist = probe_layers(n_layers)
    prototypes = h.prototypes(family["anchors"], plist)
    fam = Family(h, family)
    boundary = family["prefix"] + " " + NEUTRAL
    passages = {"pre": family["prefix"], "preN": boundary,
                **{f"postN{c}": boundary + " " + clue for c, clue in enumerate(family["clues"])}}
    out, cache = [], {}
    for config in config_list:
        if config.get("kind") != "masked_context":
            raise ValueError("not a masked-context configuration")
        donor = config["donor"]
        for arm in ("clean", "sham", "norm", "push0", "push1"):
            # clean and norm do not depend on the configuration
            key = arm if arm in ("clean", "norm") else None
            if key is not None and key in cache:
                result = cache[key]
            else:
                result = {when: fam.read(arm, donor, text, prototypes) for when, text in passages.items()}
                if key is not None:
                    cache[key] = result
            row = ledger.write("history_arm", {"word": family["word"], "family_sha256": digest(family), "arm": arm,
                                               **config, "probe_layers": plist, "bridge": NEUTRAL,
                                               "null_context": NULL_CONTEXT, "span_tokens": fam.span}, result)
            out.append(row)
    return out
