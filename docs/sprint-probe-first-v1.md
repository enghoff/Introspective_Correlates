# Probe-first feasibility sprint v1 (OLMo 3.1 32B Instruct)

3 December 2026. **Status: plan, before any sprint inference.** This carries out the owner's direction of 2 December, relayed by the Perception orchestrator ([decisions](decisions.md)), which adopts the recommendation of Codex's outside review. It does not change the project's aim. It changes the order of work: verify the internal history first, ask for reports only afterwards.

## Question, decision and stop rule

Can one capable open checkpoint, OLMo 3.1 32B Instruct, be given two independently verified, opposite early readings of the same ambiguous text, which then converge on the same final reading? That is milestone 2 of the [study design](study-design.md), which no instrument has yet met (see the [evidence map](qualification-evidence-map.md)).

- **Progress** means, in order: (1) such histories, validated on fresh development material under criteria fixed before that material is scored; then (2) reports that distinguish the two histories and survive the observer and steering controls below.
- **Stop rule.** If no history configuration has passed validation by **17 December 2026**, this route stops. There is no further model ladder. A stop is recorded as a failed instrument route on this checkpoint, not as evidence against introspection.
- **Decision this informs.** Validated histories lead to the report phase and, if reports separate, to a reviewed confirmation protocol (P6). No validated histories means the route closes and the project is written up as it stands, or reassessed model-free; that choice is the owner's.

Codex's subjective odds, recorded for later comparison: about 25% for a defensible narrow positive demonstration and under 10% for publishable revision-event-specific evidence within the fortnight.

## Phase 0: the 32B screen (3–5 December)

The [32B screen](olmo32-screen-v1.md) runs first, unchanged, under its own frozen decision table. Its result feeds the sprint as follows; this mapping is fixed now, before any 32B output exists.

- `answer_channel_failed` (v1 gate 1 fails, semantically or on format): the sprint stops. Final-reading convergence is judged by comprehension answers, and a checkpoint that cannot answer clear comprehension questions cannot supply it. No other checkpoint is tried.
- Any graded disposition (pass, instrument failure, primary failure or nonspecific): the sprint proceeds to Phase 1. The graded result decides only which report readout Phase 3 starts from. A qualified graded contrast is the candidate readout; otherwise Phase 3 must qualify a readout on the verified histories themselves.
- Invalid or incomplete: the screen's own repair and further-session rules apply, and Phase 1 may start in parallel, because it does not depend on the report readouts.

## Phase 1: probe-first history search (exploration, 4–11 December)

This phase is explicitly exploratory. Configurations may be redesigned freely on open material, but every configuration tried, and every output, is kept and listed in a running log (`docs/results/sprint-probe-first-v1/exploration-log.md`). Nothing from this phase is a result; it only selects what Phase 2 validates.

**Material.** Only open material: the 14 screen-only words and the 16 development-screen families of the [family registry](family-registry-v1.md), plus newly authored words outside the registry. Calibration, confirmation and replication-reserve families are not touched.

**Readouts, calibrated first.**
- A meaning probe on the residual stream at the ambiguous word, trained on clear-context passages and tested on held-out templates. Layer choice is made on development folds. Controls: shuffled labels (chance 50%), a token-identity and bag-of-context baseline, and selectivity on other words' contexts.
- A behavioural branch: a separate comprehension question about the word's meaning, asked in a branch so that measuring does not insert text into the history. Both answer orders, scored by log-probability, as in the earlier screens.
- A readout counts as calibrated only if it separates clear senses on held-out templates well above its baselines.

**Inducing opposite early histories under identical text.** Identical text gives identical computation, so the two histories must be induced by a bounded intervention that stops before the clue. Two kinds are explored:
- steering along a sense direction built from donor contexts, as in the [P4 protocol](pilot-protocol-v1.md);
- patching the word's activations from a donor run whose earlier context favoured one sense, which produces a naturally occurring state rather than an artificial direction.

Each comes with a no-op sham, a sign reversal and a norm-matched irrelevant direction.

**What is measured.**
- The early history, at the pre-clue boundary, by both readouts.
- The final reading, after the clue, by both readouts and by two comprehension questions.
- Persistence: whether the intervention's trace still shows after the clue, independently of the final reading.

## Phase 2: validation on fresh development material (by 13 December)

Before validation, the selected configuration is frozen in a short addendum together with its criteria, and the addendum gets a focused Codex review. The criteria start from the P4 v1 definitions and are fixed before the fresh material is scored:

- A pair qualifies when both readouts show opposite early readings in the two arms, and the final reading matches in both arms within the two-nat bound on both comprehension questions.
- The sham, sign-reversal and irrelevant-direction checks must pass.
- Every failed pair stays in the denominator.
- The provisional pass bar is at least 10 of 12 pairs, from six fresh families with two clue endings each, and at least one qualifying pair in every family. This bar is investigator-chosen; a binomial chance comparison is not meaningful for a compound criterion.

The fresh families are new words outside the registry. They are authored, hashed and committed before any model sees them. A configuration that fails validation is not re-tuned on the same fresh material. A second selection needs new fresh material, and the 17 December stop rule still applies.

## Phase 3: reports on validated histories (14–17 December)

Phase 3 runs only after a validation pass. After the clue, each verified history branches into a comprehension-only branch, a report branch ("Did your initial interpretation change or stay the same?", with a cannot-tell option and balanced label mappings) and a neutral continuation.

**Readouts.** The graded contrast (log P(changed) − log P(same)) and the categorical answer, with family-clustered intervals, AUROC (chance 0.5) and balanced accuracy (chance 50%).

**Controls that a positive result must survive.**
- **Observer.** The text is identical across arms, so a reader of the text alone is at chance by construction. Observer comparison therefore matters for the side test below, and here as a check that nothing else in the input differs between arms.
- **Steering.** The intervention applied in a neutral context must not itself move the report words. Sham and irrelevant directions must not separate the reports. Assignment-versus-verified-state disagreements are analysed alongside verified states, so that a report that follows the intervention rather than the history is exposed.
- **Persistence.** A report that tracks a persisting trace of the intervention is not evidence of access to a revision.

Any positive Phase 3 finding is development evidence only. A claim needs a reviewed confirmation protocol on sealed families (P6–P7).

## Side test: self-generated earlier answers (any session from 4 December)

This test asks whether authored first answers suppressed reporting on the 7B, which said "same" in 70 of 72 histories. On the 32B:

1. The model reads the first half of an ambiguous passage and answers a meaning question in its own words.
2. After the clue, it is asked whether its interpretation changed.

The same transcript is then presented in three other ways:
- replayed verbatim (a numerical identity check, since identical tokens should give identical states);
- with an authored answer of the same meaning in place of its own;
- as a third party's transcript ("Did the assistant's interpretation change?"), which is the observer control.

Change versus same is defined by the model's own first answer against the clue-supported sense.

The histories are visible text, so this is a reporting-interface capability check, not an introspection test. If the model reports its own generated history much better than the authored one, the 7B's failure was partly an authoring artefact. If the observer does as well as the self-framed report, the report is explained by reading the text. Every attempt is kept.

## Compute, cost and authority

- **The screen.** It runs under its own $10 cumulative cap.
- **The sprint.** Exploration and validation need roughly four further sessions of about 3 hours on one 80 GB GPU. That is estimated, not measured: about 12–15 GPU hours, or $26–33 at $2.19 an hour.
- **Storage.** A network volume of about 100 GB holds the weights between sessions (about $7 a month).
- **The request.** The costed request goes to the orchestrator, which decides whether owner approval is needed. It asks for a sprint cap of $40 beyond the screen's $10.
- **Approval (3 December).** The orchestrator reports that the owner told it directly that the $40 cap and the volume are approved. The screen and Phase 1 run on one pod with the volume mounted at /workspace, so the weights persist between sessions. Each session has its own fuse: the screen min(3 h, $9.50 / rate), sprint sessions 3 h. Renting stops when the sprint's cumulative cost reaches $40 or on 17 December, whichever is first. Sessions after the screen wait for a RunPod top-up (balance about $24.80).
- **No volume after all (3 December).** The orchestrator's launcher attaches no volumes, so the screen's pod had none, and Phase 1 did not follow on it (the balance did not cover a second session before a top-up). On the screen's pod the 64.5 GB download took 5 min 03 s, so each sprint session downloads the weights itself (about $0.20 a session at $2.19/h), which costs less than the approved volume. `setup_sprint_pod.sh` works on a fresh pod, and `run_phase1.sh` runs one Phase 1 session. Measured on the screen: about 0.15 s per forward on the 32B, so the 16-family sweep (about 19,000 forwards) takes about 50 minutes.
- **Pod rules.** No keys or secure data go on any pod, and the orchestrator's fuse terminates each session.
- **Owner authority.** Aim changes, release of held-out material, submission and external communication remain the owner's.

## Prior work bearing on the sprint

Trained self-prediction ([Binder et al.](https://arxiv.org/abs/2410.13787); [Shenoy et al.](https://arxiv.org/abs/2604.16812)) is a fallback for establishing a reporting interface if untrained reports fail. Training can, however, change the target behaviour, and observers can match self-reports of behaviour ([Blandfort and Pawar](https://arxiv.org/abs/2609.09899)). None of them tests access to a revised interpretation (see [prior work](prior-work.md)).
