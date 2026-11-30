# Referent/payload resource2 port and amendment: focused independent criticism

30 November 2026. Reviewer: fresh read-only Claude general-purpose subagent, used as the fallback because the owner's default Codex reviewer was out of credit until 22:30 IST. Reviewed snapshot `d339b50b4063b8f427d78e4c5db30bf4ca277d0c`, clean tree. This is criticism, not approval.

## Prompt (summary of the exact brief)

The brief set hard limits: read-only; no model load; no real wrapper, helper or child call; nothing under D:/ic-data. It asked a focused review of the port `pilot/reference/launch_referent_v1_resource2.py`, its test, and the draft `docs/referent-payload-resource-disposition-v2.md`, against the reviewed mapped wrapper and the frozen study. The questions:

1. Is the port truly constants-only, and are the constants right?
2. Is the bound source set adequate?
3. Can two windows or children occur, and is the first real use safe given D:/ic-data contents?
4. Does the port interact with the child's preconditions or audit?
5. Is authority or evidence overstated?
6. The ported test, plus two of the reviewer's own corruptions.

## Response record (condensed, not verbatim)

**No validity-critical defect is reachable by an ordinary run, crash, abort or re-run.** On current D:/ic-data contents the first use is safe:

- the glob matches exactly the two withheld windows;
- no resource2 path exists;
- the model directory and helper inputs exist;
- 112 GiB of disk is free.

The constants are correct. The base protocol's status line matches exactly. The scientific path is unchanged since `4b77abe`. All 23 ported checks pass.

**High priority (fix before freeze).**

- **H1. No adjudicator for external records.** The study's child audit sees only the output directory. A launch through a prohibited older wrapper under another name would pass byte for byte, because both older wrappers gate on a substring that is present. Leaving these checks to an unfixed "independent review" conflicts with fixing criteria before results. A written checklist or an adjudicator is needed, placed outside `pilot/referent/`. It should cover:
  - a single passing spot as the last line;
  - floor, commit and earliest time for every spot line;
  - the reservation and the log digest;
  - the spot-to-window gap;
  - 61 samples at or above 9,126,805,504 B;
  - receipt sources and command;
  - pre-spawn age and timeout;
  - a trusted digest taken from the exit record;
  - the manifest commit;
  - the inventory.
- **H2. Authority and closure records incomplete.**
  - The owner direction is not in `decisions.md`.
  - "Both consumed" was misattributed to the v1 supplement; it is in the resource1 result README and manifest, and `decisions.md` says "no third retry".
  - Base protocol lines 117 and 142 are not acknowledged.
  - There is no Authority paragraph and no void clause.

**Moderate.**

- **M1. The spot schedule against the 40-minute hold.** The mapped attempt2 spot of 8.978 GiB would fail 9.0 GiB. Eight spots at five-minute spacing exceed the hold. The hold length was ambiguous. A guard trip would lose the single model attempt; this is resource loss, not bias.
- **M2. "Constants only" is inaccurate.**
  - The source list is new and explicit; it binds 2 of 9 referent files and not `material-v1.json`, `checkpoints.py`, `modeling.py` or `run.py`, which are mitigated by the clean-tree and HEAD checks.
  - `pilot/analyze.py` is unbound everywhere, a gap that predates the port.
  - The list also drops the resource1 wrapper.
  - The glob is broader.
  - `sha`/`save` are inlined.
  - `legacy_helper_note` is dropped.
- **M3. The test does not pin the changed constants.** Five mutations pass all 23 checks: floor 6 GiB, cap 18,000 s, deadline 2027, the 0.5B model directory, and a dropped base-freeze check.
- **M4. The "0.2-0.5 s per call fits comfortably" claim contradicts the base protocol.** The protocol calls 0.35 s/call "not measured throughput" and gives its own planning comparator of 684.42 s.
- **M5. Mapped disclosures missing.** Console preservation including exit 79, no off-log readings, verbatim notices, the bytes bound by the receipt, and the conditional guard pass.

**Minor.**

- Concurrent invocations would leave two passing lines (foreground rule).
- The child writes `__pycache__`, which is ignored.
- The plan is stale.
- The fixed status date requires a freeze on 30 November.
- This is a fallback review.

The reviewer's scratch mutations are in `…\scratchpad\r3\mutate.py`, outside git. Digests include: base `bbe54f41…3bd9`, v1 supplement `605c196a…c038`, v2 draft `e3a8e56a…d243`, port `5c8bec41…b6`, child `5f164c45…1d73`, attempt1 window and receipt `47e67ddf…a6a8` / `22795e55…05cd`, resource1 window and receipt `01904300…73e6` / `c7cc200c…26b4`.

## Investigator answers

- **H1. Fixed.** `pilot/reference/adjudicate_referent_v1_resource2.py` is placed outside `pilot/referent/` and bound by the wrapper. It runs the unchanged child audit, then fixes every item the reviewer listed:
  - the receipt identity and the commit against the child manifest;
  - bound sources;
  - 61 samples at 8.5 GiB with spacing;
  - the exact command, 1,800-second timeout, exit 0, no timeout, the child reaped, and the console digest;
  - the trusted digest taken from the exit record;
  - pre-spawn age;
  - the spot log (digest, index, spacing, deadline, fixed floor, commit, an earliest time of 20:30 IST, a single passing last line, a 0-60 s gap);
  - the reservation;
  - the `referent-payload-v1-*` inventory.

  `check_referent_resource2_adjudication.py` ports all 32 mapped adjudication cases and adds three, for 35. Removing the external checks fails 30 of them.
- **H2. Fixed.** The amendment now has a "What this overrides" section quoting base lines 117 and 142, the v1 sentence, the resource1 README and manifest decision, and the `decisions.md` "no third retry". It has an Authority section with the owner's two messages verbatim and a void clause, and it preserves the orchestrator allocation verbatim. `decisions.md` records the owner's words.
- **M1. Fixed procedurally.** At most two spots per hold, at the notice and five minutes later, leave at least 30 of the 40 minutes for the window and child. The 9.0 GiB rationale is stated, including that 8.978 GiB would have failed it. A failure goes to the owner's rental decision. The wrapper's eight-spot cap remains a mechanical outer bound.
- **M2. Corrected.** The amendment describes the port's real differences and the binding scope, including the pre-existing `analyze.py` gap and the dropped note.
- **M3. Fixed.** A constants control pins the floor, cap, child, deadline, spot rules, output and prior windows to the helper, guard and child `PROFILE`. There is also an exact command and timeout check and an unfrozen-base refusal. All five mutations are now detected. The launch suite has 26 cases.
- **M4. Corrected.** The amendment cites the base protocol's 684.42 s comparator and its "not measured" caveats.
- **M5. Added.**
- **Minor.**
  - The foreground rule is kept.
  - The freeze is on 30 November.
  - The plan is updated in the freeze commit.

There is no second round. No validity-critical finding was raised, and the high-priority repairs are covered by named controls and the mutation results above.
