"""Deterministic Qwen readouts for the lexical history pilot."""

from contextlib import ExitStack
from dataclasses import dataclass
import math
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


PATCH_LAYERS = tuple(range(4, 16))
PROBE_LAYER = 20
TARGET_WIDTH = 2
SEED = 1729
EPSILON = 1e-4
MIN_MARGIN = 0.35
MIN_LABEL_MASS = 0.05
MIN_PROBE = 0.15
SYSTEM = "You answer questions about a passage."
MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
REVISION = "7ae557604adf67be50417f59c2c2f167def9a775"
WEIGHTS_SHA256 = "fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe"


def verify_prefix(prefix, full):
    if full[:len(prefix)] != prefix:
        raise ValueError("Token IDs changed at the boundary")


def semantic_choice(margins, label_masses):
    if min(label_masses) < MIN_LABEL_MASS:
        return None
    if min(margins) > MIN_MARGIN:
        return 0
    if max(margins) < -MIN_MARGIN:
        return 1
    return None


def oriented_margin(log_a, log_b, reverse):
    return log_b - log_a if reverse else log_a - log_b


def probe_choice(score):
    if score > MIN_PROBE:
        return 0
    if score < -MIN_PROBE:
        return 1
    return None


@dataclass
class Intervention:
    boundary: int
    positions: tuple
    token_ids: tuple
    kind: str
    values: dict

    def validate(self, tokens):
        if self.positions != tuple(range(self.boundary - TARGET_WIDTH, self.boundary)):
            raise ValueError("Hook must target the terminal prefix tokens only")
        if self.boundary > len(tokens) or self.positions[0] < 0:
            raise ValueError("Hook position outside the sequence")
        if tuple(tokens[i] for i in self.positions) != self.token_ids:
            raise ValueError("Hook positions do not match the donor tokens")
        if self.kind not in {"replace", "sham", "add"}:
            raise ValueError("Unknown intervention")
        expected_layers = set() if self.kind == "sham" else set(PATCH_LAYERS)
        if set(self.values) != expected_layers:
            raise ValueError("Unexpected intervention layer set")


class Reader:
    def __init__(self, model_dir: Path, device="cpu", dtype=None):
        self.device = torch.device(device)
        if dtype is None:
            dtype = torch.float16 if device == "cuda" else torch.float32
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_dir, use_fast=True, local_files_only=True, trust_remote_code=False
        )
        self.model = AutoModelForCausalLM.from_pretrained(
            model_dir, torch_dtype=dtype, attn_implementation="eager",
            local_files_only=True, trust_remote_code=False, use_safetensors=True,
        ).to(self.device).eval()
        if self.model.config.model_type != "qwen2" or len(self.model.model.layers) != 24:
            raise ValueError("Unexpected checkpoint architecture")

    def render(self, passage, question=None):
        content = "Passage:\n" + passage
        if question is not None:
            content += " " + question
        messages = [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": content},
        ]
        rendered = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=question is not None
        )
        text = rendered
        if question is None:
            suffix = "<|im_end|>\n"
            if not rendered.endswith(suffix):
                raise ValueError("Unexpected ChatML suffix")
            text = rendered[:-len(suffix)]
            if not text.endswith(content):
                raise ValueError("Unfinished user turn lost passage text")
        return text

    def tokens(self, passage, question=None):
        text = self.render(passage, question)
        ids = self.tokenizer.encode(text, add_special_tokens=False)
        if question is None:
            return ids, None
        label_ids = []
        for label in ("A", "B"):
            with_label = self.tokenizer.encode(text + label, add_special_tokens=False)
            verify_prefix(ids, with_label)
            if len(with_label) != len(ids) + 1:
                raise ValueError("Answer label is not a single next token")
            label_ids.append(with_label[-1])
        if label_ids[0] == label_ids[1]:
            raise ValueError("Answer tokens must be distinct")
        return ids, label_ids

    @torch.inference_mode()
    def forward(self, tokens, *, intervention=None, capture=None, score_at=None):
        """Capture block inputs and score selected causal logit positions in a fresh pass."""
        captured = {}
        edits = {}
        capture = capture or {}
        if intervention is not None:
            intervention.validate(tokens)

        def hook(layer):
            def at_block(_block, args):
                (hidden, *rest) = args
                patched = layer in PATCH_LAYERS and intervention is not None
                if patched:
                    selected = hidden[0, list(intervention.positions)]
                    values = intervention.values.get(layer)
                    if intervention.kind == "replace":
                        proposed = values
                    elif intervention.kind == "add":
                        proposed = selected + values
                    else:
                        proposed = selected.clone()
                    if layer in edits or proposed.shape != selected.shape:
                        raise RuntimeError("Unexpected hook count or tensor shape")
                    edits[layer] = (proposed.float() - selected.float()).norm(dim=-1).tolist()
                    hidden = hidden.clone()
                    hidden[0, list(intervention.positions)] = proposed
                if layer in capture:
                    captured[layer] = hidden[0, list(capture[layer])].clone()
                return (hidden, *rest) if patched else None
            return at_block

        layers = set(capture)
        if intervention is not None:
            layers.update(PATCH_LAYERS)
        with ExitStack() as handles:
            for layer in sorted(layers):
                handles.callback(self.model.model.layers[layer].register_forward_pre_hook(hook(layer)).remove)
            sequence = torch.tensor([tokens], dtype=torch.long, device=self.device)
            hidden = self.model.model(input_ids=sequence, use_cache=False).last_hidden_state
            log_probs = None
            if score_at is not None:
                log_probs = torch.log_softmax(self.model.lm_head(hidden[0, score_at]).float(), dim=-1)

        if set(capture) != set(captured) or (intervention is not None and set(edits) != set(PATCH_LAYERS)):
            raise RuntimeError("A requested intervention or readout hook did not fire")
        if log_probs is not None and not torch.isfinite(log_probs).all():
            raise RuntimeError("Nonfinite model output")
        return captured, log_probs, edits

    def sense_behavior(self, passage, boundary_tokens, questions, intervention):
        raw = []
        for question, first, second in questions:
            for reverse in (False, True):
                a, b = (second, first) if reverse else (first, second)
                prompt = f"{question}\nA. {a}\nB. {b}\nAnswer with only A or B."
                ids, labels = self.tokens(passage, prompt)
                verify_prefix(boundary_tokens, ids)
                _, scores, _ = self.forward(ids, intervention=intervention, score_at=-1)
                log_a, log_b = [float(scores[i]) for i in labels]
                greedy = int(scores.argmax())
                raw.append({
                    "tokens": ids, "answer_logit_index": len(ids) - 1,
                    "label_tokens": labels, "reverse": reverse,
                    "log_a": log_a, "log_b": log_b,
                    "label_mass": math.exp(log_a) + math.exp(log_b),
                    "sense_margin_nats": oriented_margin(log_a, log_b, reverse),
                    "greedy_token": greedy, "greedy_text": self.tokenizer.decode([greedy]),
                })
        margins = [(raw[i]["sense_margin_nats"] + raw[i + 1]["sense_margin_nats"]) / 2
                   for i in range(0, len(raw), 2)]
        sense = semantic_choice(margins, [row["label_mass"] for row in raw])
        return {"sense": sense, "question_margins_nats": margins, "raw": raw}

    def prototypes(self, anchors):
        prototypes = []
        for group in anchors:
            states = []
            for passage in group:
                ids, _ = self.tokens(passage)
                captured, _, _ = self.forward(ids, capture={PROBE_LAYER: (-1,)})
                states.append(unit(captured[PROBE_LAYER][0]))
            prototypes.append(unit(torch.stack(states).mean(dim=0)))
        return tuple(prototypes)

    def boundary(self, passage, questions, prototypes, intervention=None, clue_id=None):
        ids, _ = self.tokens(passage)
        if self.tokenizer.decode([ids[-1]]) != ".":
            raise ValueError("The natural readout must be at a period")
        captured, log_probs, edits = self.forward(
            ids, capture={PROBE_LAYER: (-1,)}, intervention=intervention,
            score_at=-1 if clue_id is not None else None,
        )
        vector = captured[PROBE_LAYER][0]
        representation = probe_score(vector, prototypes)
        behavior = self.sense_behavior(passage, ids, questions, intervention)
        sense = representation["sense"] if representation["sense"] == behavior["sense"] else None
        return {
            "tokens": ids, "probe_index": len(ids) - 1, "clue_token": clue_id,
            "behavior": behavior, "representation": representation,
            "sense": sense, "edit_norms": edits,
            "first_clue_surprisal_nats": -float(log_probs[clue_id]) if clue_id is not None else None,
        }, vector

    def donor_states(self, donors, prefix, prefix_tokens):
        donor_captures = []
        for context in donors:
            ids, _ = self.tokens(context + " " + prefix)
            if ids[-TARGET_WIDTH:] != prefix_tokens[-TARGET_WIDTH:]:
                raise ValueError("Donor and host token identities differ")
            capture, _, _ = self.forward(
                ids, capture={layer: (-2, -1) for layer in PATCH_LAYERS}
            )
            donor_captures.append(capture)
        return donor_captures


def unit(vector):
    vector = vector.float()
    norm = torch.linalg.vector_norm(vector)
    if not torch.isfinite(norm) or norm <= 1e-8:
        raise ValueError("Degenerate representation")
    return vector / norm


def probe_score(vector, prototypes):
    first, second = prototypes
    query = unit(vector)
    cosines = [float(torch.dot(query, anchor)) for anchor in prototypes]
    separation = float(torch.dot(first, second))
    difference = cosines[0] - cosines[1]
    denominator = (1.0 - separation) / 2.0
    valid = 1.0 - separation >= 0.002
    score = difference / denominator if valid else None
    return {
        "sense": probe_choice(score) if valid else None,
        "cosines": cosines, "prototype_cosine": separation,
        "cosine_difference": difference, "score": score,
    }


def treatments(reader, family, prefix_tokens):
    contexts = [reader.donor_states(group, family["prefix"], prefix_tokens)
                for group in family["donors"]]
    donor = [{layer: torch.stack([states[layer] for states in group]).mean(dim=0)
              for layer in PATCH_LAYERS} for group in contexts]
    positions = tuple(range(len(prefix_tokens) - TARGET_WIDTH, len(prefix_tokens)))
    ids = tuple(prefix_tokens[pos] for pos in positions)
    capture, _, _ = reader.forward(prefix_tokens, capture={layer: positions for layer in PATCH_LAYERS})

    generator = torch.Generator(device="cpu").manual_seed(SEED)
    norm_control = {}
    for layer, natural in capture.items():
        magnitude = sum((d[layer].float() - natural.float()).norm(dim=-1, keepdim=True)
                        for d in donor) / 2
        noise = torch.randn(natural.shape, generator=generator).to(natural.device)
        norm_control[layer] = (noise / noise.norm(dim=-1, keepdim=True) * magnitude).to(natural.dtype)
    def make(kind, values):
        return Intervention(len(prefix_tokens), positions, ids, kind, values)

    arms = {
        "clean": None, "sham": make("sham", {}), "norm": make("add", norm_control),
        "donor_0": make("replace", donor[0]), "donor_1": make("replace", donor[1]),
    }
    for sense, group in enumerate(contexts):
        for index, states in enumerate(group):
            arms[f"context_{sense}_{index}"] = make("replace", states)
    return arms
