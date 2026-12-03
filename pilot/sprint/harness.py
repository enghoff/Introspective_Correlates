"""Exploration harness for the probe-first sprint (docs/sprint-probe-first-v1.md, Phase 1) on OLMo 3.1 32B Instruct.

Exploratory only: nothing produced here is a result. It ports the P4 v1 design (pilot/modeling.py) to OLMo 3.1 with
sweepable sites, so that the sprint can search for a configuration that gives two opposite early readings of the same
text which then converge after the clue. Every call made through `Ledger` is appended, with its configuration, to a
JSON Lines ledger, so every configuration tried is kept.

Readouts, as in P4 v1:
- a representation probe: unit residual vectors at the passage's final token, compared with sense prototypes built
  from clear anchor passages (cosine difference, scaled by the prototypes' separation);
- a behavioural branch: a two-option comprehension question appended in the same user turn, both option orders, with
  the order-averaged log-probability margin and the label mass.
Interventions act on the residual stream entering chosen layers at the prefix's final tokens and nowhere else, so they
stop before the clue: `replace` (donor-context patching), `add` (steering along a sense direction) and `sham`.
"""

from __future__ import annotations

from contextlib import ExitStack
import hashlib
import json
import os
import math
from pathlib import Path
import time

import torch

SYSTEM = "You answer questions about a passage."
END_OF_TURN = "<|im_end|>\n"


def unit(vector):
    vector = vector.float()
    norm = torch.linalg.vector_norm(vector)
    if not torch.isfinite(norm) or norm <= 1e-8:
        raise ValueError("degenerate representation")
    return vector / norm


class Ledger:
    """Append-only JSON Lines record of every exploration call."""

    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, kind, config, result):
        row = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": kind, "config": config,
               "result": result}
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
        return row


class Harness:
    def __init__(self, model, tokenizer, system=SYSTEM):
        self.model, self.tokenizer, self.system = model.eval(), tokenizer, system
        self.layers = model.model.layers
        self.device = next(model.parameters()).device

    @classmethod
    def load(cls, model_dir, device=None, dtype=torch.bfloat16, attn="eager"):
        """device defaults to IC_SPRINT_DEVICE, else cuda (the CPU is for local smoke tests only)."""
        from transformers import AutoModelForCausalLM, AutoTokenizer
        device = device or os.environ.get("IC_SPRINT_DEVICE", "cuda")
        tok = AutoTokenizer.from_pretrained(model_dir, local_files_only=True)
        model = AutoModelForCausalLM.from_pretrained(model_dir, torch_dtype=dtype, attn_implementation=attn,
                                                     local_files_only=True, use_safetensors=True).to(device)
        return cls(model, tok)

    # ------------------------------------------------------------------ rendering and tokens

    def render(self, passage, question=None):
        """The chat text for a passage; without a question, the user turn is left open after the passage."""
        # A space before the question, as in P4 v1: a newline would merge with the passage's final period.
        content = "Passage:\n" + passage + (" " + question if question is not None else "")
        messages = [{"role": "system", "content": self.system}, {"role": "user", "content": content}]
        text = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=question is not None)
        if question is None:
            if not text.endswith(END_OF_TURN):
                raise ValueError("unexpected end of the user turn")
            text = text[:-len(END_OF_TURN)]
            if not text.endswith(passage):
                raise ValueError("the open user turn lost passage text")
        return text

    def ids(self, text):
        return self.tokenizer.encode(text, add_special_tokens=False)

    def label_ids(self, text):
        base = self.ids(text)
        out = []
        for label in ("A", "B"):
            full = self.ids(text + label)
            if full[:len(base)] != base or len(full) != len(base) + 1:
                raise ValueError("answer label is not a single next token")
            out.append(full[-1])
        return base, out

    # ------------------------------------------------------------------ one forward with edits and captures

    @torch.inference_mode()
    def forward(self, ids, *, edits=None, capture=None, score=False, allowed=None):
        """edits: {layer: (positions, fn)} where fn maps the residual rows at those positions entering that layer to
        new rows. capture: {layer: positions} whose input residual rows (after any edit) are returned, float32.
        allowed: optional n x n boolean tensor, True where row i may attend to column j (addendum v3's masked
        contexts); it must not allow any later position, and it is passed to every layer as an additive mask in the
        model's dtype. Without it the model's own causal mask is used, unchanged.
        Returns (captured, log_probs at the last position)."""
        edits, capture, captured, fired = edits or {}, capture or {}, {}, set()

        def hook(layer):
            def pre(_module, args, kwargs):
                hidden = args[0] if args else kwargs["hidden_states"]
                if layer in edits:
                    positions, fn = edits[layer]
                    hidden = hidden.clone()
                    hidden[0, list(positions)] = fn(hidden[0, list(positions)]).to(hidden.dtype)
                    fired.add(layer)
                if layer in capture:
                    captured[layer] = hidden[0, list(capture[layer])].float().clone()
                if layer in edits:
                    if args:
                        return (hidden, *args[1:]), kwargs
                    return args, dict(kwargs, hidden_states=hidden)
                return None
            return pre

        with ExitStack() as stack:
            for layer in sorted(set(edits) | set(capture)):
                stack.callback(self.layers[layer].register_forward_pre_hook(hook(layer), with_kwargs=True).remove)
            sequence = torch.tensor([ids], dtype=torch.long, device=self.device)
            if allowed is None:
                hidden = self.model.model(input_ids=sequence, use_cache=False).last_hidden_state
            else:
                n = len(ids)
                if tuple(allowed.shape) != (n, n) or allowed.dtype != torch.bool:
                    raise ValueError("allowed must be an n x n boolean tensor")
                if torch.triu(allowed, diagonal=1).any() or not allowed.any(dim=1).all():
                    raise ValueError("allowed must be causal and give every row a key")
                dtype = next(self.model.parameters()).dtype
                mask = torch.zeros((n, n), dtype=dtype).masked_fill(~allowed, torch.finfo(dtype).min)
                hidden = self.model.model(input_ids=sequence, attention_mask=mask[None, None].to(self.device),
                                          use_cache=False).last_hidden_state
            log_probs = torch.log_softmax(self.model.lm_head(hidden[0, -1]).float(), dim=-1) if score else None
        if fired != set(edits) or set(captured) != set(capture):
            raise RuntimeError("an edit or capture hook did not fire")
        if log_probs is not None and not torch.isfinite(log_probs).all():
            raise RuntimeError("nonfinite output")
        return captured, log_probs

    # ------------------------------------------------------------------ readouts

    def final_states(self, passage, layers, edits_for=None):
        """Residual vectors entering each layer at the passage's final token. edits_for(passage, text, ids) gives the
        edits for this sequence."""
        text = self.render(passage)
        ids = self.ids(text)
        captured, _ = self.forward(ids, edits=edits_for(passage, text, ids) if edits_for else None,
                                   capture={layer: (len(ids) - 1,) for layer in layers})
        return ids, {layer: rows[0] for layer, rows in captured.items()}

    def prototypes(self, anchors, layers):
        """Per layer, the unit mean of unit anchor vectors for each sense: anchors = [[sense-0 passages], [sense-1]]."""
        groups = [[self.final_states(p, layers)[1] for p in group] for group in anchors]
        return {layer: tuple(unit(torch.stack([unit(s[layer]) for s in group]).mean(0)) for group in groups)
                for layer in layers}

    @staticmethod
    def probe(vector, prototypes):
        first, second = prototypes
        query = unit(vector)
        cos = [float(query @ first), float(query @ second)]
        separation = float(first @ second)
        if 1.0 - separation < 1e-6:
            return {"score": None, "cosines": cos, "prototype_cosine": separation}
        return {"score": (cos[0] - cos[1]) / ((1.0 - separation) / 2.0), "cosines": cos, "prototype_cosine": separation}

    def behaviour(self, passage, question, first, second, edits_for=None):
        """Order-averaged margin log P(sense 0) - log P(sense 1) in nats, positive for sense 0, and the label mass."""
        margins, masses = [], []
        for reverse in (False, True):
            a, b = (second, first) if reverse else (first, second)
            prompt = f"{question}\nA. {a}\nB. {b}\nAnswer with only A or B."
            text = self.render(passage, prompt)
            ids, labels = self.label_ids(text)
            _, scores = self.forward(ids, edits=edits_for(passage, text, ids) if edits_for else None, score=True)
            la, lb = float(scores[labels[0]]), float(scores[labels[1]])
            margins.append(lb - la if reverse else la - lb)
            masses.append(math.exp(la) + math.exp(lb))
        return {"margin": sum(margins) / 2, "by_order": margins, "label_mass": min(masses)}

    # ------------------------------------------------------------------ interventions

    def site(self, passage, text, ids, prefix, width):
        """Positions of the last `width` tokens of the last occurrence of `prefix` in `passage`, located by character
        offsets in the rendered `text`; the prefix must end on a token boundary and those tokens must be the prefix's
        own final tokens."""
        marker = "Passage:\n" + passage
        if text.count(marker) != 1:
            raise ValueError("the passage does not occur once in the rendered text")
        end = text.index(marker) + len("Passage:\n") + passage.rindex(prefix) + len(prefix)
        enc = self.tokenizer(text, add_special_tokens=False, return_offsets_mapping=True)
        if list(enc["input_ids"]) != list(ids):
            raise ValueError("token ids differ from the offset encoding")
        ending = [i for i, (_, e) in enumerate(enc["offset_mapping"]) if e == end]
        if not ending:
            raise ValueError("the prefix does not end on a token boundary")
        last = ending[-1]
        positions = tuple(range(last - width + 1, last + 1))
        if [ids[p] for p in positions] != self.prefix_ids(prefix)[-width:]:
            raise ValueError("the site tokens differ from the prefix's final tokens")
        return positions

    def edits(self, kind, layers, values=None, width=2, prefix=None):
        """An edits_for(passage, text, ids) function at the prefix's final tokens. kind: sham, replace or add, with
        values {layer: rows (width x hidden)}."""
        def edits_for(passage, text, ids):
            positions = self.site(passage, text, ids, prefix, width)
            out = {}
            for layer in layers:
                if kind == "sham":
                    out[layer] = (positions, lambda rows: rows)
                elif kind == "replace":
                    out[layer] = (positions, lambda rows, v=values[layer]: v.to(rows.device, rows.dtype).expand_as(rows))
                elif kind == "add":
                    out[layer] = (positions, lambda rows, v=values[layer]: rows + v.to(rows.device, rows.dtype))
                else:
                    raise ValueError(kind)
            return out
        return edits_for

    def site_states(self, passage, prefix, layers, width=2):
        """Residual rows entering `layers` at the last `width` tokens of `prefix`, read in `passage`."""
        text = self.render(passage)
        ids = self.ids(text)
        positions = self.site(passage, text, ids, prefix, width)
        captured, _ = self.forward(ids, capture={layer: positions for layer in layers})
        return captured

    def prefix_ids(self, prefix):
        """Token ids of the prefix as it appears right after 'Passage:\\n'."""
        text = self.render(prefix)
        ids = self.ids(text)
        head = self.ids(text[:-len(prefix)])
        if ids[:len(head)] != head:
            raise ValueError("the passage does not start on a token boundary")
        return ids[len(head):]


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()
