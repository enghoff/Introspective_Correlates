"""One-site past-only interchange, fixed readout and full-vocabulary reduction."""

from contextlib import ExitStack
import math


class DegenerateFit(ValueError):
    """Valid clear observations did not yield the specified fixed readout."""


def forward(reader, layout, arm="clean", source=None, suffix=None):
    import torch

    if arm not in {"clean", "sham", "main", "wrong", "mismatch"}:
        raise ValueError("unknown interchange arm")
    if suffix is not None and (type(suffix) is not int or suffix not in (0, 1)):
        raise ValueError("invalid suffix index")
    prefix_ids = layout["input_ids"]
    ids = prefix_ids if suffix is None else layout["branches"][suffix]["input_ids"]
    if (not prefix_ids or ids[:len(prefix_ids)] != prefix_ids
            or any(type(v) is not int or v < 0 for v in ids)):
        raise ValueError("invalid or changed input prefix")
    boundary, wrong = layout["boundary_index"], layout["wrong_index"]
    if (type(boundary) is not int or boundary != len(prefix_ids)-1
            or type(wrong) is not int or not 0 <= wrong < boundary):
        raise ValueError("invalid aligned boundary/wrong site")
    if suffix is not None and layout["branches"][suffix]["score_index"] != len(ids)-1:
        raise ValueError("target score is not the final input projection")
    if arm == "clean":
        if source is not None:
            raise ValueError("clean received a donor")
    elif (source is None or source.dtype != torch.bfloat16 or tuple(source.shape) != (1536,)
          or not torch.isfinite(source).all()):
        raise ValueError("invalid retained BF16 source vector")
    position = wrong if arm == "wrong" else boundary
    raw = {}
    trace = {"hook_calls": {"14": 0, "24": 0}, "boundary_index": boundary,
             "edit_position": position, "changed_positions": []}

    def at_fourteen(_module, args):
        trace["hook_calls"]["14"] += 1
        hidden = args[0]
        if hidden.dtype != torch.bfloat16 or tuple(hidden.shape) != (1, len(ids), 1536):
            raise ValueError("unexpected block-14 input")
        raw["h14_boundary_before"] = hidden[0,boundary].detach().cpu().clone().contiguous()
        raw["h14_wrong_before"] = hidden[0,wrong].detach().cpu().clone().contiguous()
        raw["edit_before"] = hidden[0,position].detach().cpu().clone().contiguous()
        proposed = hidden
        if arm != "clean":
            proposed = hidden.clone()
            proposed[0,position] = source.to(device=hidden.device)
            trace["changed_positions"] = torch.nonzero((proposed != hidden).any(dim=-1)[0], as_tuple=False).flatten().tolist()
            if any(p != position for p in trace["changed_positions"]):
                raise ValueError("interchange altered another position")
        raw["h14_boundary_after"] = proposed[0,boundary].detach().cpu().clone().contiguous()
        raw["edit_after"] = proposed[0,position].detach().cpu().clone().contiguous()
        return None if arm == "clean" else (proposed, *args[1:])

    def at_twenty_four(_module, args):
        trace["hook_calls"]["24"] += 1
        hidden = args[0]
        if hidden.dtype != torch.bfloat16 or tuple(hidden.shape) != (1, len(ids), 1536):
            raise ValueError("unexpected block-24 input")
        raw["h24"] = hidden[0,boundary].detach().cpu().clone().contiguous()

    if len(reader.model.model.layers) != 28:
        raise ValueError("unexpected decoder depth")
    with torch.inference_mode(), ExitStack() as stack:
        stack.enter_context(reader.model.model.layers[14].register_forward_pre_hook(at_fourteen))
        stack.enter_context(reader.model.model.layers[24].register_forward_pre_hook(at_twenty_four))
        output = reader.model(input_ids=torch.tensor([ids], dtype=torch.long, device=reader.device), use_cache=False)
        raw["projected_logits"] = output.logits[0,-1].detach().cpu().clone().contiguous()
    # Caller must retain all returned raw tensors before checking/scoring.
    return raw, trace


def check_trace(raw, trace, layout, arm, source=None):
    import torch

    if arm not in {"clean", "sham", "main", "wrong", "mismatch"}:
        raise ValueError("unknown arm")
    if (set(trace) != {"hook_calls", "boundary_index", "edit_position", "changed_positions"}
            or type(trace["hook_calls"]) is not dict or set(trace["hook_calls"]) != {"14", "24"}
            or any(type(n) is not int or n != 1 for n in trace["hook_calls"].values())):
        raise ValueError("invalid exact hook counts")
    boundary = layout["boundary_index"]
    position = layout["wrong_index"] if arm == "wrong" else boundary
    if (type(trace["boundary_index"]) is not int or trace["boundary_index"] != boundary
            or type(trace["edit_position"]) is not int or trace["edit_position"] != position):
        raise ValueError("wrong declared site")
    changes = trace["changed_positions"]
    if type(changes) is not list or len(changes) > 1 or any(type(p) is not int or p != position for p in changes):
        raise ValueError("invalid changed-position trace")
    fields = {"h14_boundary_before", "h14_wrong_before", "h14_boundary_after", "edit_before", "edit_after", "h24", "projected_logits"}
    if set(raw) != fields:
        raise ValueError("unexpected raw fields")
    for key,value in raw.items():
        shape = (151936,) if key == "projected_logits" else (1536,)
        if value.dtype != torch.bfloat16 or tuple(value.shape) != shape or not torch.isfinite(value).all():
            raise ValueError("invalid raw tensor")
    actual_change = not torch.equal(raw["edit_before"],raw["edit_after"])
    if changes != ([position] if actual_change else []):
        raise ValueError("changed-position trace contradicts tensors")
    if arm == "clean":
        if source is not None or actual_change:
            raise ValueError("clean changed or received source")
    else:
        if (source is None or source.dtype != torch.bfloat16 or tuple(source.shape) != (1536,)
                or not torch.isfinite(source).all() or not torch.equal(raw["edit_after"], source)):
            raise ValueError("replacement does not equal retained source")
        if arm == "sham" and actual_change:
            raise ValueError("sham changed host bytes")
    if arm == "wrong":
        if not torch.equal(raw["h14_boundary_before"],raw["h14_boundary_after"]):
            raise ValueError("wrong-site hook changed boundary")
        if not torch.equal(raw["edit_before"],raw["h14_wrong_before"]):
            raise ValueError("wrong-site before differs from retained first-name state")
    elif (not torch.equal(raw["h14_boundary_before"],raw["edit_before"])
          or not torch.equal(raw["h14_boundary_after"],raw["edit_after"])):
        raise ValueError("boundary/edit tensors disagree")


def fit(ledger, prefix_raw):
    import torch

    rows = [r for r in ledger["rows"] if r["partition"] == "fit"]
    if len(rows) != 32 or set(prefix_raw) != {r["id"] for r in rows}:
        raise ValueError("fit requires precisely the 32 clear fit prefixes")
    means = []
    for label in (0,1):
        features = []
        for r in rows:
            if r["class"] == label:
                h = prefix_raw[r["id"]]["h24"]
                if h.dtype != torch.bfloat16 or tuple(h.shape) != (1536,) or not torch.isfinite(h).all():
                    raise ValueError("invalid fit feature")
                features.append(h.double())
        if len(features) != 16:
            raise ValueError("unbalanced fit classes")
        means.append(torch.stack(features).mean(dim=0))
    v, m = means[0]-means[1], (means[0]+means[1])/2
    scale = max(float(torch.linalg.vector_norm(mu)) for mu in means)
    norm = float(torch.linalg.vector_norm(v))
    if not math.isfinite(norm) or not math.isfinite(scale) or norm <= 0 or scale <= 0 or norm/scale < .001:
        raise DegenerateFit("fixed class centroid separation is degenerate")
    return {"mu_first": means[0], "mu_second": means[1], "v": v, "m": m}


def reduce(raw, target_ids, fitted):
    import torch
    from score import check_metrics

    if (type(target_ids) is not list or len(target_ids) != 2 or len(set(target_ids)) != 2
            or any(type(i) is not int or not 0 <= i < 151936 for i in target_ids)):
        raise ValueError("invalid full-vocabulary target IDs")
    if set(fitted) != {"mu_first", "mu_second", "v", "m"}:
        raise ValueError("invalid readout fields")
    for value in fitted.values():
        if value.dtype != torch.float64 or tuple(value.shape) != (1536,) or not torch.isfinite(value).all():
            raise ValueError("invalid FP64 readout")
    if (not torch.equal(fitted["v"],fitted["mu_first"]-fitted["mu_second"])
            or not torch.equal(fitted["m"],(fitted["mu_first"]+fitted["mu_second"])/2)):
        raise ValueError("readout coordinates differ from means")
    denominator = float(torch.dot(fitted["v"],fitted["v"]))
    if denominator <= 0 or not math.isfinite(denominator):
        raise ValueError("degenerate fixed readout")
    h, logits = raw["h24"], raw["projected_logits"]
    if (h.dtype != torch.bfloat16 or tuple(h.shape) != (1536,) or not torch.isfinite(h).all()
            or logits.dtype != torch.bfloat16 or tuple(logits.shape) != (151936,) or not torch.isfinite(logits).all()):
        raise ValueError("invalid raw observation for reduction")
    logp = logits.double() - torch.logsumexp(logits.double(),dim=0)
    red,blue = (float(logp[i]) for i in target_ids)
    result = {"r": float(2*torch.dot(h.double()-fitted["m"],fitted["v"])/denominator),
              "red_logp": red, "blue_logp": blue, "L": red-blue,
              "mass": math.exp(red)+math.exp(blue),
              "normalization_residual_nats": abs(float(torch.logsumexp(logp,dim=0)))}
    check_metrics(result)
    return result
