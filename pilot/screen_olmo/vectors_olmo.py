"""Gate-3 vectors for v1-olmo: identical to pilot/screen/vectors.py except the width is the profile's hidden size."""

import model_path_olmo

LAYERS = (0, 2)


def concept_vectors(extract_raw, concepts, baselines):
    """Unit vectors v[(concept, layer)] = unit(mean_tokens(concept) - mean_words(mean_tokens(baseline)))."""
    import torch

    if set(extract_raw) != set(concepts) | set(baselines) or set(concepts) & set(baselines):
        raise ValueError("extraction words differ from material")
    vectors = {}
    for layer in LAYERS:
        def word_mean(word):
            h = extract_raw[word][f"h{layer}"]
            if h.dtype != torch.bfloat16 or h.ndim != 2 or h.shape[0] < 1 or not torch.isfinite(h).all():
                raise ValueError("invalid extraction capture")
            return h.double().mean(dim=0)
        base = torch.stack([word_mean(w) for w in baselines]).mean(dim=0)
        for concept in concepts:
            diff = word_mean(concept) - base
            norm = float(torch.linalg.vector_norm(diff))
            if not torch.isfinite(diff).all() or not norm > 1e-6:
                raise ValueError(f"degenerate concept vector {concept} at block output {layer}")
            vectors[(concept, layer)] = diff / norm
    return vectors


def median_norm(clean_raw, layer):
    """Median L2 norm over all sentence-text tokens of one clean prompt (mean of the two middle values if even)."""
    import torch

    h = clean_raw[f"h{layer}"]
    if h.dtype != torch.bfloat16 or h.ndim != 2 or not torch.isfinite(h).all():
        raise ValueError("invalid clean capture")
    value = float(torch.quantile(torch.linalg.vector_norm(h.double(), dim=1), 0.5))
    if not value > 0:
        raise ValueError("degenerate median norm")
    return value


def make_delta(alpha, scale, vector):
    import torch

    if vector.dtype != torch.float64 or tuple(vector.shape) != (model_path_olmo.HIDDEN,):
        raise ValueError("FP64 unit vector required")
    return (float(alpha) * float(scale) * vector).to(torch.bfloat16)


def zero_delta():
    import torch
    return torch.zeros(model_path_olmo.HIDDEN, dtype=torch.bfloat16)
