---
name: introspection-review
description: Obtain an independent critical review of an experimental protocol, instrument or result claim.
---

Use AGENTS.md and the frozen design. Give a fresh reviewer a self-contained question, actual design/code/tests or result artifacts, source identities and split status. Ask for concrete threats to validity, leakage, causal bypass, selection bias, wording, controls, precision and unsupported claims. The reviewer has read-only scope and no access to sealed confirmation results before their authorized reading.

Start each checkpoint with a fresh context and a bounded prompt listing only the needed artifacts. Identify the reviewed snapshot and request a prioritized response with concrete failure tests. Save reviewer, date, prompt, response and answers under docs/reviews/. Address findings with fixes and verification or a reasoned limitation. Repeat only where substantive changes require it; after two rounds, resolve validity-critical disagreements explicitly. Never describe self-review or failed review as independent approval. If no independent reviewer is available, record the pending checkpoint and advance unrelated development work.
