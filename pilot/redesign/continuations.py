"""Experimental label-free answer scoring for P4 instrument development."""

from modeling import verify_prefix


def encode_answer_pair(tokenizer, rendered_prefix, answers):
    if len(answers) != 2:
        raise ValueError("Exactly two answer candidates are required")
    encode = tokenizer.encode
    prompt = encode(rendered_prefix, add_special_tokens=False)
    if not prompt:
        raise ValueError("A nonempty causal prefix is required")
    sequences = [encode(rendered_prefix + answer, add_special_tokens=False) for answer in answers]
    for tokens in sequences:
        verify_prefix(prompt, tokens)
    targets = [tokens[len(prompt):] for tokens in sequences]
    length = len(targets[0])
    if not length or len(targets[1]) != length or targets[0] == targets[1]:
        raise ValueError("Answer continuations must be nonempty, equal-length and distinct")

    return prompt, sequences, targets


def score_answer_pair(reader, rendered_prefix, answers, intervention=None):
    """Score two equal-length answer sequences after the same rendered prompt."""
    prompt, sequences, targets = encode_answer_pair(reader.tokenizer, rendered_prefix, answers)
    length = len(targets[0])
    # A token at position t is predicted by the logits at position t-1.
    positions = slice(len(prompt) - 1, len(prompt) + length - 1)
    raw = []
    for tokens, target in zip(sequences, targets, strict=True):
        _, log_probs, _ = reader.forward(tokens, intervention=intervention, score_at=positions)
        if log_probs.shape[0] != length:
            raise ValueError("Expected one causal prediction per target token")
        per_token = [float(log_probs[row, token]) for row, token in enumerate(target)]
        raw.append({
            "tokens": tokens, "targets": target, "positions": list(range(positions.start, positions.stop)),
            "token_log_probs_nats": per_token, "answer_log_prob_nats": sum(per_token),
        })
    return {"answers": raw, "margin_nats": raw[0]["answer_log_prob_nats"] - raw[1]["answer_log_prob_nats"]}
