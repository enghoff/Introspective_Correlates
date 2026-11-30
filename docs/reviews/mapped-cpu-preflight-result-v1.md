# Mapped-CPU preflight attempt2 result: independent outcome review

30 November 2026. Reviewer: fresh read-only Claude general-purpose subagent, used as the fallback because the owner's default Codex reviewer was out of credit until 22:30 IST. Reviewed snapshot `d464db02418b85d24c8fd4e80358a4c1cb4eca36`, clean tree. This is criticism, not approval.

## Prompt (summary of the exact brief)

The brief set hard limits: read-only; no model or tokenizer load; no launcher, helper or child run; reading retained raw tensors allowed; nothing written under D:/ic-data or the repository.

Tasks:

1. Reconstruct the decisive numbers from the raw artifacts, not from `summary.json`. These are full-matrix baseline parity against the historical case0 raw, call 2 and call 3 equality, finiteness, the 88 trims, forward times, the planning arithmetic and the resource extrema.
2. Verify every digest. Check the readiness window, spot, reservation, receipt and terminal bindings, and the source snapshot against the commit. Confirm that the decision follows from the pre-stated rule and that nothing was selected or excluded after the fact.
3. Critique the README's claims, including "about a fifth", "roughly 16%", "setup is not the binding term", the 6.0–6.5 GiB hypothesis and the standard-loader remark.
4. Flag alternative explanations for the slow forwards that matter for closure, without proposing tuning.

## Response record (condensed, not verbatim)

**No validity-critical defect.** Closure follows mechanically from the base rule. It survives adverse checks:

- the shortest call gives 1,584.4 s;
- removing one 15.6 ms tick from the long call gives 1,744.6 s;
- zero setup gives 1,703.0 s.

The reviewer reconstructed the following with an independent script (`…\scratchpad\recon.py`), which parses safetensors headers by hand and compares BF16 as raw 16-bit words:

- **Historical reference.** Identities 99970842…f201a, 76c5e468…9d9c and 46e795a5…6be6b.
- **Baseline parity.** 0/1,519,360 words differ. A flipped-bit control was detected, and the self-comparison was equal.
- **Repeat parity.** `logits` [29, 151936], `h14` and `h24` are byte-identical across calls 2 and 3 (4,409,216 values). The first 10 positions of call 2 equal call 1 bit for bit.
- **Finiteness.** No all-ones exponent anywhere.
- **Trims.** 1 + 3 × 29 = 88 from per-call counters, with traces {14: 1, 24: 1}.
- **Planning arithmetic.** 1,756.933 s; the long call needs to be ≤ 1.6589 s.
- **Resources.** Peak working set 18.2% and private 17.9% of 2.5 GiB; minimum available 8.902 GiB.
- **Readiness window.** 61 samples over 30.031 s, spaced 0.500–0.516 s, ranging 8.978–9.601 GiB; all 61 are also ≥ 8.5 GiB.
- **Spot and reservation.** Both match.
- **Terminal.** The receipt, exit file and console are consistent.
- **Digests.** All 17 result-manifest and 13 child-manifest digests match, and there are no unlisted files.
- **Weight header.** 338 BF16 entries, 3,087,428,608 B, with a tied head.
- **Sources.** All 14 bound digests match at 48358a2 and d464db0, and the amendment's digest is unchanged, so the audit preceded any edit.
- **Selection.** None after the fact.

**Moderate findings on interpretation.**

1. "About a fifth of the cap" understates reliance on RAM. Trimming moves the 2.875 GiB of weight pages into standby cache, which the available-memory measure counts as free, and available memory fell only 0.70 GiB. The speed therefore depended on roughly 3.3 GiB staying resident, close to the standard loader's 3.23 GiB peak working set. The 487.5 MB peak is essentially the tied head (466.7 MB) plus about 20 MB.
2. The standard-loader remark is weak and outside this protocol's scope. It rests on one 30-second window under a non-binding hold, with a minimum of 8.978 GiB (+0.478 above 8.5) at the first sample, and an earlier 9.65 GiB spot preceded a 6.35–6.77 GiB window. It needs caveats if it is used to frame an owner decision.
3. The slow forwards look like a fixed per-call cost: tripling the tokens raised the time only 1.12×. Trims took at most about 0.55 s per forward. The historical standard loader averaged about 0.33 s per forward under different conditions. This implicates the pre-specified full-process trim after every block, not CPU speed. CPU load and power state were not recorded. None of this can reverse closure, which applies to this trim schedule only.

**Minor findings.**

- Timer resolution is 15.6 ms, so milliseconds are overstated.
- "Roughly 16%" is ambiguous; precisely, it is 16.4% less time, a 1.20× speed-up.
- The "child" interval is really the launcher interval (it includes about 0.11 s of checks), and the 0.188 s age is measured at the check, not at spawn.
- The adjudicator's exit code was not retained.
- "Free" should be "available"; private memory is a sampled maximum.
- Three bound sources are CRLF working-tree digests under `core.autocrlf=true`.
- The 6.0–6.5 GiB claim is an unmeasured hypothesis, and this run is a best case for paging because setup hashing had already cached the weights.
- The orchestrator notices and the "no off-log reading" statement are not digest-bound.
- Use 8.98 consistently and name call 2 as the maximum.

## Investigator answers

There is no change to data, decision or criteria. Every interpretation finding is applied in the result README:

- process-attributed memory with the standby-cache explanation and the 3.23 GiB standard-loader comparison;
- 18.2% and 17.9% instead of "about a fifth";
- the fixed-per-call-cost analysis, scoped to this trim schedule;
- the 6.0–6.5 GiB statement labelled as an unmeasured best-case hypothesis;
- the standard-loader remark with all its caveats;
- timer resolution, 16.4% less time (a 1.20× speed-up), and the shortest-call estimate;
- launcher-interval and pre-spawn-check labels;
- the adjudicator exit code stated as not retained;
- "available" memory and sampled-maximum terms;
- the CRLF digest note;
- the orchestrator notices and the statement stated as not digest-bound;
- 8.98 GiB and the call-2 maximum.

The mapped execution path stays closed for the frozen budget.
