"""Explicit BF16 vocabulary projection and FP64 native normalization primitives."""


def normalize_projection(projected_logits):
    import torch
    if (projected_logits.dtype != torch.bfloat16 or projected_logits.ndim != 1 or
            projected_logits.numel() < 2 or not torch.isfinite(projected_logits).all()):
        raise ValueError('Expected a finite one-dimensional BF16 vocabulary projection')
    # Preserve the raw projected tensor separately before this operation in the
    # runner. FP64 normalization is part of the new, prospectively pinned profile.
    return torch.log_softmax(projected_logits.double(), dim=-1)


def project_prefix(reader, tokens):
    """Raw-prefix no-cache forward; no question, labels, hooks or intervention."""
    import torch
    if not tokens or any(type(token) is not int or token < 0 for token in tokens):
        raise ValueError('Expected literal nonempty token IDs')
    with torch.inference_mode():
        sequence = torch.tensor([tokens], dtype=torch.long, device=reader.device)
        hidden = reader.model.model(input_ids=sequence, use_cache=False).last_hidden_state
        projection = reader.model.lm_head(hidden[0, [-1]])[0].cpu().contiguous()
    if projection.dtype != torch.bfloat16 or projection.ndim != 1:
        raise ValueError('Unexpected vocabulary projection profile')
    return projection
