# Research skill audit

Audited the three tracked skills on 2026-11-28 before using them. The audit identified three operational gaps.

- The instrument skill specified expected outcomes but left room to set the stopping rule after seeing model output. Freeze positive, null and broken control criteria first. Verify the token boundaries, score, hook and readout branches in the real path.
- The review skill required a fresh reviewer but gave no bounded execution or snapshot procedure. Start a context with the minimum input at each checkpoint, identify the snapshot and request concrete failure tests. Save the prompt as well as the response and disposition.
- The survey skill required source URLs without checking that a cited identifier resolves to the intended work. Verify bibliographic identity before counting a lead.

The workspace sandbox rejected the skill edits. The pending patch is at `E:/ic-data/research-skills.patch`. The orchestrator has a request to apply and commit it. The research can apply the audit findings together with AGENTS.md while the source update waits.
