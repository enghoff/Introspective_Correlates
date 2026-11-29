# Working in this repository

The aim is to establish whether model self-reports causally track independently measured interpretive revisions. Read README.md, docs/study-design.md, docs/plan.md and the latest decisions before working. The proposal and its future protocol versions govern experiments.

## Research conduct

- Lead with the finding, magnitude, uncertainty and implication in plain language. Give units, denominator, chance value and comparison for every reported measure.
- Own authorized work through completion; maintain the plan and leave reproducible handoffs. Routine implementation choices are the investigator's. Continue from the plan without waiting for a new owner prompt. Request MEDIA resources through the bridge and advance independent work while a grant is pending. Changing the project's aim, paid-resource commitments, releasing held-out material, submission or external communication requires owner authority.
- Standing continuation rule: after completing a batch, review or commit, immediately advance the next authorized action in docs/plan.md without waiting for the owner to say continue. A failed experimental gate stops that route, not the project: record it, reassess as required, and pursue independent authorized work. Stop only for an explicit owner pause, an authority boundary requiring an owner decision with no independent work remaining, or a genuine blocker. Keep study stopping rules, resource limits and confirmation gates intact. Do not report ongoing background work unless an actual worker or continuation mechanism is running.
- Answer status questions briefly within ongoing work, then resume the next plan action; a status request is not a stop or pause instruction. Verify the continuation mechanism's actual state before claiming autonomous work will persist. If its state is absent, report that fact and restore the explicitly authorized project goal when available; do not imply an idle session is working.
- State a study's question, what outcome changes the next decision, and its stopping condition before running it. Step back after two unsuccessful redesigns and consider a genuinely different route.
- Fix evaluation criteria before the results they judge. Calibrate with known-positive, known-null and deliberately broken controls first. A changed criterion must be recorded and evaluated on fresh material.
- Keep development, calibration and confirmation datasets separate by ambiguity family; matched pairs stay together. Confirmation is read only under the frozen protocol. Expose leakage or accidental unblinding and retire affected confirmation material.
- Record negative, ambiguous and withdrawn results with the reason. Distinguish a failed instrument from a failed hypothesis. Avoid tuning until a hoped-for finding appears.
- Evaluate alternative causal explanations, especially report-word steering, prompt inference, confidence, surprisal, artefacts of interventions and historical-state persistence. Keep evaluator labels and intervention assignments out of the model's input.
- Treat common-sense discrepancies by their effect on validity. Log harmless deviations and continue; correct or suspend invalidating ones. No silent exclusions or selective result reporting.
- Obtain a fresh independent review of the protocol and scoring instrument before confirmatory evaluation and of claims before submission. Preserve questions, findings, answers and unresolved limitations in docs/reviews/. Do not invent review approval. If unavailable, continue independent development work and record pending review.
- Record model revision, tokenizer, chat template, dependency versions, device, precision, code commit, dataset fingerprint, seeds, intervention timing, parameters, raw outputs and analysis command. Keep generated data and weights out of git; retain manifests and small auditable results.
- Survey primary literature before settling novelty or a major design choice. Record search date, reading depth, contradictory evidence, licence and actual reproduction status. Distinguish evidence from hypotheses.
- Reproduce measurement faults before fixing them. Preserve meaningful historical results and owner decisions. Avoid overwriting other sessions' edits.

Use the repository skills under .agents/skills/ for measurement, research review, and survey. CLAUDE.md points here. No Perception machine, credential, spending allowance, gate or dataset access is inherited automatically. Use free/local compute initially, estimate paid work from measured throughput and obtain approval for the spending. Never store credentials.

Record completed work in git with a clear commit. Keep current status and next action in docs/plan.md, and owner decisions in docs/decisions.md.
