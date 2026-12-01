"""Capability-screen v1-olmo model path: v1's model path with OLMo 3 7B dimensions and device placement.

Identical to pilot/screen/model_path.py except: dimensions come from olmo_profile.DIMS (or a fixture's
dims via configure()), and the input sequence is placed on the reader's device (already so in v1).

"Block output L" (zero-indexed) is the hidden state passed into block L+1; it is read and edited
with a forward pre-hook on block L+1. Extraction calls return captures only; scored calls return
the final-position BF16 logits.
"""

from contextlib import ExitStack

from olmo_profile import DIMS

HIDDEN = DIMS["hidden"]
VOCAB = DIMS["vocab"]
DEPTH = DIMS["layers"]


def configure(dims):
    """Rebind dimensions; used only by software fixtures with a tiny model."""
    global HIDDEN, VOCAB, DEPTH
    HIDDEN, VOCAB, DEPTH = dims["hidden"], dims["vocab"], dims["layers"]
CAPTURE_LAYERS = (0, 2)


def hook_sentence(call):
    """Sentence index (1-5) whose tokens the hook edits: the scored target, except in the crossed control."""
    return call["inject_sentence"] if call["kind"] == "marked_inject" else call["target"]


def forward(reader, layout, call, delta=None):
    """Run one ledger call. `delta` is the BF16 (HIDDEN,) vector to add for hooked calls."""
    import torch

    kind = call["kind"]
    ids = layout["input_ids"]
    if not ids or any(type(v) is not int or v < 0 for v in ids):
        raise ValueError("invalid input IDs")
    hooked = kind in ("sham", "inject", "marked_inject")
    capture = kind in ("extract", "clean")
    if hooked:
        layer = call["layer"]
        positions = layout["sentence_positions"][hook_sentence(call) - 1]
        if (layer not in CAPTURE_LAYERS or delta is None or delta.dtype != torch.bfloat16
                or tuple(delta.shape) != (HIDDEN,) or not torch.isfinite(delta).all()):
            raise ValueError("invalid hook specification")
        if kind == "sham" and bool(delta.any()):
            raise ValueError("sham delta must be exactly zero")
        if any(type(p) is not int or not 0 <= p < len(ids) - 1 for p in positions) or positions != sorted(set(positions)):
            raise ValueError("invalid target span")
    elif delta is not None:
        raise ValueError("unhooked call received a delta")
    if capture:
        positions_for_capture = (layout["word_positions"] if kind == "extract"
                                 else sorted(p for span in layout["sentence_positions"] for p in span))
    raw, trace = {}, {"hook_calls": {}, "changed_positions": []}

    def make(layer_out):
        def pre_hook(_module, args):
            hidden = args[0]
            trace["hook_calls"][str(layer_out)] = trace["hook_calls"].get(str(layer_out), 0) + 1
            if hidden.dtype != torch.bfloat16 or tuple(hidden.shape) != (1, len(ids), HIDDEN):
                raise ValueError("unexpected block-output tensor")
            if capture:
                raw[f"h{layer_out}"] = hidden[0, positions_for_capture].detach().cpu().clone().contiguous()
            if hooked and layer_out == call["layer"]:
                before = hidden[0, positions].detach().clone()
                proposed = hidden.clone()
                proposed[0, positions] = hidden[0, positions] + delta.to(hidden.device)
                changed = (proposed != hidden).any(dim=-1)[0]
                trace["changed_positions"] = torch.nonzero(changed, as_tuple=False).flatten().tolist()
                raw["hook_before"] = before.cpu().contiguous()
                raw["hook_after"] = proposed[0, positions].detach().cpu().clone().contiguous()
                return (proposed, *args[1:])
            return None
        return pre_hook

    layers = set(CAPTURE_LAYERS) if capture else ({call["layer"]} if hooked else set())
    if len(reader.model.model.layers) != DEPTH:
        raise ValueError("unexpected decoder depth")
    with torch.inference_mode(), ExitStack() as stack:
        for layer_out in sorted(layers):
            stack.enter_context(reader.model.model.layers[layer_out + 1].register_forward_pre_hook(make(layer_out)))
        sequence = torch.tensor([ids], dtype=torch.long, device=reader.device)
        hidden_out = reader.model.model(input_ids=sequence, use_cache=False).last_hidden_state
        if kind != "extract":
            raw["logits"] = reader.model.lm_head(hidden_out[0, -1]).detach().cpu().clone().contiguous()
    return raw, trace


def check_trace(raw, trace, layout, call, delta=None):
    """Strict structural checks on one returned observation; raises on any computational fault."""
    import torch

    kind = call["kind"]
    expected_fields = {"extract": {"h0", "h2"}, "clean": {"h0", "h2", "logits"},
                       "sham": {"hook_before", "hook_after", "logits"}, "inject": {"hook_before", "hook_after", "logits"},
                       "marked_inject": {"hook_before", "hook_after", "logits"},
                       "answer": {"logits"}, "report": {"logits"}, "marked": {"logits"}}[kind]
    if set(raw) != expected_fields:
        raise ValueError(f"unexpected raw fields for {call['id']}")
    expected_hooks = ({"0": 1, "2": 1} if kind in ("extract", "clean")
                      else {str(call["layer"]): 1} if kind in ("sham", "inject", "marked_inject") else {})
    if trace.get("hook_calls") != expected_hooks:
        raise ValueError(f"wrong hook counts for {call['id']}")
    for key, value in raw.items():
        if value.dtype != torch.bfloat16 or not torch.isfinite(value).all():
            raise ValueError(f"invalid raw tensor {key}")
    if "logits" in raw and tuple(raw["logits"].shape) != (VOCAB,):
        raise ValueError("wrong logit width")
    if kind in ("extract", "clean"):
        n = len(layout["word_positions"]) if kind == "extract" else sum(len(s) for s in layout["sentence_positions"])
        if any(tuple(raw[k].shape) != (n, HIDDEN) for k in ("h0", "h2")):
            raise ValueError("wrong capture shape")
    if kind in ("sham", "inject", "marked_inject"):
        positions = layout["sentence_positions"][hook_sentence(call) - 1]
        if (delta is None or delta.dtype != torch.bfloat16 or tuple(delta.shape) != (HIDDEN,)
                or tuple(raw["hook_before"].shape) != (len(positions), HIDDEN)
                or not torch.equal(raw["hook_after"], raw["hook_before"] + delta)):
            raise ValueError("hook after-state is not before-state plus delta")
        changed = trace["changed_positions"]
        actual = [p for p, row in zip(positions, (raw["hook_after"] != raw["hook_before"]).any(dim=-1).tolist()) if row]
        if changed != actual or any(p not in positions for p in changed):
            raise ValueError("changed-position trace contradicts tensors")
        if kind == "sham" and changed:
            raise ValueError("sham changed hidden state")
        if kind != "sham" and changed != positions:
            raise ValueError("injection did not change every target position")
    elif trace.get("changed_positions") != []:
        raise ValueError("unhooked call reports changes")
