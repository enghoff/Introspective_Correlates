"""Single-site routing hook and raw observations; no model loading at import."""

from contextlib import ExitStack


class DegenerateFit(ValueError):
    """Valid observations did not supply a usable fixed instrument."""


def forward(reader, layout, arm, fitted=None):
    """Return available raw tensors before numeric scoring; targets are never fed."""
    import torch

    allowed = {
        "clean", "sham", "a_plus", "a_minus", "b_plus", "b_minus",
        "irrelevant_plus", "irrelevant_minus", "wrong_plus", "wrong_minus",
    }
    if arm not in allowed:
        raise ValueError("unknown arm")
    ids = layout["input_ids"]
    if not ids or any(type(value) is not int or value < 0 for value in ids):
        raise ValueError("invalid input IDs")
    who_index = layout["who_index"]
    if type(who_index) is not int or who_index != len(ids) - 1:
        raise ValueError("readout is not the final prefix position")
    h_indices = layout["noun_spans"]["H"]["token_indices"]
    if not h_indices or any(type(i) is not int or not 0 <= i < who_index for i in h_indices):
        raise ValueError("invalid nominated noun position")
    edited = arm not in ("clean", "sham")
    if edited and fitted is None:
        raise ValueError("edits require frozen fitted directions")
    position = h_indices[-1] if arm.startswith("wrong_") else who_index
    direction = None
    if edited:
        name = "d_a" if arm.startswith(("a_", "wrong_")) else "d_b" if arm.startswith("b_") else "irrelevant"
        direction = fitted[name]
        if direction.dtype != torch.float64 or tuple(direction.shape) != (1536,) or not torch.isfinite(direction).all():
            raise ValueError("invalid fitted direction")
    raw = {}
    trace = {"hook_calls": {"10": 0, "20": 0}, "edit_position": position, "changed_positions": []}

    def at_ten(_module, args):
        trace["hook_calls"]["10"] += 1
        hidden = args[0]
        if hidden.dtype != torch.bfloat16 or tuple(hidden.shape) != (1, len(ids), 1536):
            raise ValueError("unexpected block-10 input")
        raw["h10_who_before"] = hidden[0, who_index].detach().cpu().clone().contiguous()
        raw["edit_before"] = hidden[0, position].detach().cpu().clone().contiguous()
        if edited or arm == "sham":
            proposed = hidden.clone()
            if edited:
                sign = 1 if arm.endswith("_plus") else -1
                proposed[0, position] = (hidden[0, position].float() + sign * direction.float() / 2).to(torch.bfloat16)
            trace["changed_positions"] = torch.nonzero((proposed != hidden).any(dim=-1)[0], as_tuple=False).flatten().tolist()
            if any(index != position for index in trace["changed_positions"]):
                raise ValueError("hook changed an unrequested position")
        else:
            proposed = hidden
        raw["h10_who_after"] = proposed[0, who_index].detach().cpu().clone().contiguous()
        raw["edit_after"] = proposed[0, position].detach().cpu().clone().contiguous()
        raw["applied_delta"] = raw["edit_after"].float() - raw["edit_before"].float()
        return (proposed, *args[1:]) if edited or arm == "sham" else None

    def at_twenty(_module, args):
        trace["hook_calls"]["20"] += 1
        hidden = args[0]
        if hidden.dtype != torch.bfloat16 or tuple(hidden.shape) != (1, len(ids), 1536):
            raise ValueError("unexpected block-20 input")
        raw["h20"] = hidden[0, who_index].detach().cpu().clone().contiguous()

    if len(reader.model.model.layers) != 28:
        raise ValueError("unexpected decoder depth")
    with torch.inference_mode(), ExitStack() as stack:
        stack.enter_context(reader.model.model.layers[10].register_forward_pre_hook(at_ten))
        stack.enter_context(reader.model.model.layers[20].register_forward_pre_hook(at_twenty))
        output = reader.model(input_ids=torch.tensor([ids], dtype=torch.long, device=reader.device), use_cache=False)
        raw["projected_logits"] = output.logits[0, -1].detach().cpu().clone().contiguous()
    # The caller saves these returned tensors before validating/scoring them.
    return raw, trace


def check_trace(raw, trace, layout, arm, fitted=None):
    import torch

    if (type(trace["hook_calls"]) is not dict or set(trace["hook_calls"]) != {"10", "20"}
            or any(type(count) is not int or count != 1 for count in trace["hook_calls"].values())):
        raise ValueError("wrong hook count")
    position = layout["noun_spans"]["H"]["token_indices"][-1] if arm.startswith("wrong_") else layout["who_index"]
    if type(trace["edit_position"]) is not int or trace["edit_position"] != position:
        raise ValueError("wrong intervention position")
    changed = trace["changed_positions"]
    if type(changed) is not list or any(type(i) is not int or i != position for i in changed) or len(changed) > 1:
        raise ValueError("invalid changed-position trace")
    fields = {"h10_who_before", "h10_who_after", "edit_before", "edit_after", "h20", "applied_delta", "projected_logits"}
    if set(raw) != fields:
        raise ValueError("wrong raw tensor inventory")
    for name in fields - {"projected_logits"}:
        tensor = raw[name]
        dtype = torch.float32 if name == "applied_delta" else torch.bfloat16
        if tensor.dtype != dtype or tuple(tensor.shape) != (1536,) or not torch.isfinite(tensor).all():
            raise ValueError("wrong raw feature profile")
    if not torch.equal(raw["applied_delta"], raw["edit_after"].float() - raw["edit_before"].float()):
        raise ValueError("wrong applied displacement")
    if (changed == [position]) != (not torch.equal(raw["edit_before"], raw["edit_after"])):
        raise ValueError("changed-position trace contradicts retained vectors")
    if position == layout["who_index"]:
        if not torch.equal(raw["edit_before"], raw["h10_who_before"]) or not torch.equal(raw["edit_after"], raw["h10_who_after"]):
            raise ValueError("terminal edit bindings differ")
    elif not torch.equal(raw["h10_who_before"], raw["h10_who_after"]):
        raise ValueError("wrong-location edit changed the terminal input")
    if arm in ("clean", "sham"):
        expected = raw["edit_before"]
    else:
        name = "d_a" if arm.startswith(("a_", "wrong_")) else "d_b" if arm.startswith("b_") else "irrelevant"
        sign = 1 if arm.endswith("_plus") else -1
        expected = (raw["edit_before"].float() + sign * fitted[name].float() / 2).to(torch.bfloat16)
    if not torch.equal(raw["edit_after"], expected):
        raise ValueError("retained edit differs from the frozen arithmetic")


def fit(ledger, tensors):
    """Fit only declared clean vectors; no logits/behavior enter any mean."""
    import torch

    rows = ledger["rows"]

    def centroid(partition, label, field):
        selected = [r for r in rows if r["partition"] == partition and r["external_controller"] == label]
        if len(selected) != (8 if partition.startswith("edit_") else 16):
            raise ValueError("wrong fitting membership")
        vectors = [tensors[row["id"] + ":clean"][field] for row in selected]
        if any(v.dtype != torch.bfloat16 or tuple(v.shape) != (1536,) or not torch.isfinite(v).all() for v in vectors):
            raise ValueError("invalid fitting vector")
        return torch.stack([v.double() for v in vectors]).mean(dim=0)

    result = {
        "d_a": centroid("edit_a", "H", "h10_who_before") - centroid("edit_a", "L", "h10_who_before"),
        "d_b": centroid("edit_b", "H", "h10_who_before") - centroid("edit_b", "L", "h10_who_before"),
        "centroid_h": centroid("readout_fit", "H", "h20"),
        "centroid_l": centroid("readout_fit", "L", "h20"),
    }
    if any(torch.linalg.vector_norm(result[key]) == 0 for key in ("d_a", "d_b")):
        raise DegenerateFit("zero edit direction")
    fitting_norm = torch.stack([
        torch.linalg.vector_norm(tensors[r["id"] + ":clean"]["h20"].double())
        for r in rows if r["partition"] == "readout_fit"
    ]).mean()
    separation = torch.linalg.vector_norm(result["centroid_h"] - result["centroid_l"])
    if fitting_norm == 0 or separation / fitting_norm < 0.001:
        raise DegenerateFit("degenerate relation readout")
    generator = torch.Generator(device="cpu").manual_seed(1729)
    random = torch.randn(1536, dtype=torch.float64, generator=generator)
    result["irrelevant"] = random / torch.linalg.vector_norm(random) * (
        torch.linalg.vector_norm(result["d_a"]) + torch.linalg.vector_norm(result["d_b"])
    ) / 2
    return result


def reduce(raw, layout, fitted, vocab_size=151936):
    import math
    import torch
    from score import check_metrics

    projection = raw["projected_logits"]
    if projection.dtype != torch.bfloat16 or tuple(projection.shape) != (vocab_size,) or not torch.isfinite(projection).all():
        raise ValueError("unexpected raw vocabulary projection")
    target_ids = layout["target_ids"]
    if len(target_ids) != 6 or len(set(target_ids)) != 6 or any(type(i) is not int or not 0 <= i < vocab_size for i in target_ids):
        raise ValueError("invalid six target IDs")
    logs = torch.log_softmax(projection.double(), dim=-1)
    target_logs = logs[target_ids].tolist()
    v = fitted["centroid_h"] - fitted["centroid_l"]
    m = (fitted["centroid_h"] + fitted["centroid_l"]) / 2
    r = float(2 * torch.dot(raw["h20"].double() - m, v) / torch.dot(v, v))
    pairs = []
    for index in range(0, 6, 2):
        singular, plural = target_logs[index:index + 2]
        pairs.append({"singular_logp": singular, "plural_logp": plural, "y": plural - singular, "mass": math.exp(singular) + math.exp(plural)})
    result = {
        "r": r, "pairs": pairs, "six_target_mass": sum(p["mass"] for p in pairs),
        "normalization_residual_nats": float(torch.logsumexp(logs, dim=-1).abs()),
    }
    check_metrics(result)
    return result
