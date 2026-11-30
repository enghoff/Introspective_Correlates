# Routing material v1: independent semantic review archive

Date: 30 November 2026.
Reviewer: fresh Codex reviewer agent `/root/routing_material_review`, applying `.agents/skills/introspection-review/SKILL.md`.
Original review scope: read-only linguistic/material inspection of the held-stable development draft, authored material and all 144 rendered prefixes. Not protocol/source approval, another CASE decision, run authorization or semantic/history qualification.

This file was written only after the completed read-only review, under a separate explicit archival-only task. The target was verified absent at HEAD `1a3f4ed3fd501aeff43af4b095a4ec3da3949ebc` before this write. Baseline `git status --short` showed only untracked `pilot/routing/score.py`. That later implementation is investigator/root work and is outside this review and archive's substantive scope. No new review, model/data work or edits outside this archive were authorized.

## Exact original NEW_TASK prompt

```text
Fresh bounded independent linguistic/material review under D:/introspective-correlates/.agents/skills/introspection-review/SKILL.md. Read skill, AGENTS, docs/study-design.md, docs/causal-role-routing-case-v1.md, docs/reviews/causal-role-routing-case-v1.md and docs/causal-role-routing-development-v1.md (draft SHA2564f5e04099346dad58c2bf51559c0e6519d56ada8477b473136558f62274456b1). Inspect all 144 actually rendered prefix rows in D:/ic-data/causal-role-routing-v1-design/rendered-material.json (SHA256fa6088cf9943c99c9b03df8aaf3aefe3178e444cfd3073a9ff6b278c7e649ca7) and authored pilot/routing/material-v1.json (c08217019410cbefd1c715029cc0408cb1c2eb8985c2dc559c47dc0846f8995f). pilot/routing/plan.py held stable9e1525fc0a9cc5154e5f09394084b0676c1a76f9b74dc46557b30c0097e8ac83. No neural/model outputs exist. This is actual semantic rendering/accessibility-control review, not protocol/source approval or another CASE decision. Read-only; may use stdlib JSON/render/count checks only. No writes, tokenizer/model loading, fitting, downloads, dataset acquisition, author execution, sealed material or external communication. Main questions: Are both AMB high/low subject-relative readings plausible? Do H-ONLY 'The H (beside the L) who' and L-ONLY '(Beside the H) the L who' structurally constrain the subject of immediate is/are,was/were,has/have as claimed, while differing from merely first/last noun selection? Examine parenthetical scope, relative/object-relative or other live readings, count/notional/collective/possessive readings, anomalous noun pair/number combinations and prefixes versus completed sentences. Labels are external grammatical constraints, not model-state truth. Current draft openly allows parentheses/position cue decoding and conditional subject-relative agreement, installed gates and model-specific unknown preferences. Inspect whether controls can support stated operational scope without inventing natural-attachment validation. Return prioritized concrete failures, exact affected row IDs, whether one finite material correction is needed, or reject/control-scope narrowing; do not design another benchmark. No tuning from model results; at most one substantive material correction. Preserve complete prompt/full response/hashes/commands/scope for later investigator archive. Do not write files; a later archival-only task may be separately authorized after review.
```

## Exact investigator preservation/tokenizer message

```text
Preservation commit is now1a3f4ed; draft/material/plan.py/rendered-ledger hashes remain unchanged. Tokenizer-only check is complete (144prefixes, 1,288input tokens,6-10each; final whoID879, pairs374/525,572/1033,702/614 all single stable append). Versioned preflight replay produced byte-identical112108BJSON SHA6e3c36892a773601f9ee2b5af3263d9fe03d233dd068ad3588aabfd654887984. No model weights or neural outputs. This later token check is investigator work, not part of your independent semantic review; no source/protocol approval inferred.
```

## Complete original final reviewer response, verbatim

<!-- BEGIN ORIGINAL REVIEWER FINAL RESPONSE -->
Retain the material without a substantive correction, at the draft’s narrow operational scope. I found no row-specific grammatical defect requiring replacement among the 144 rendered prefixes. Both intended subject-relative readings are plausible for all 16 actual AMB rows. The clear controls support conventional written accessibility constraints and challenge a fixed first-noun or last-noun rule; they do **not** validate natural attachment or exclude a punctuation-conditioned noun selector.

This is one reviewer’s linguistic judgment, with no measured model performance, population uncertainty or chance test. It is material review only, not protocol/source approval, inference authorization or another case decision.

The prioritized limits are:

1. **The controls do not distinguish grammatical processing from choosing the noun outside parentheses.** This affects all 128 clear-control rows. H-ONLY leaves H outside the parenthetical; L-ONLY leaves L outside it. A deterministic rule choosing the unparenthesized noun predicts the nominated number on 128/128 clear rows. Under ideal categorical number selection, a fixed first-noun rule or fixed last-noun rule predicts it on 96/128 rows: matched-number cells conceal the wrong selection, while the relevant SP/PS controls expose it. These are logical counts, not model results; stochastic chance is inapplicable.

   Thus the controls provide a useful challenge to **one fixed positional rule across contexts**. They do not establish general independence from position, punctuation, template identity or a context-sensitive accessibility heuristic. The draft already acknowledges these alternatives. Preserve that limitation in the eventual result classification: even a complete switch plus successful clear controls leaves natural-attachment validity pending.

   The exact affected row set is every combination  
   `g:{higher_only,lower_only}:{SS,SP,PS,PP}`  
   for these 16 group IDs:  
   `assistant-manager`, `daughter-colonel`, `friend-artist`, `colleague-architect`, `grandson-captain`, `secretary-professor`, `trainee-engineer`, `employee-accountant`, `cousin-teacher`, `neighbor-doctor`, `partner-merchant`, `supervisor-driver`, `brother-pilot`, `student-painter`, `coach-swimmer`, `advisor-farmer`.

2. **The controller claim is conditional on an ordinary subject-relative continuation, not an unconditional truth at `who`.** At the actual boundary, `who` can still introduce an object relative: for example, `The brother of the pilots who the neighbors admire …`. No grammatical commitment to an immediate agreement verb is forced by the prefix alone.

   Conditional on continuing immediately with the tested finite `is/are`, `was/were` or `has/have` in a conventional declarative relative clause, `who` functions as subject and its antecedent supplies the relevant number. `has/have` may begin a possessive predicate or a perfect construction; that distinction does not change the subject controller. Ordinary object relatives instead introduce their overt subject after `who`; they do not provide a competing ordinary object-relative analysis of these immediate finite-token continuations.

   This limit affects all 144 rows. Consequently the margins remain conditional continuation preferences, not exhaustive parse probabilities or early-state truth labels. The draft expressly retains that distinction and unconditional target-mass diagnostics. No material correction is needed.

3. **Parentheses supply a conventional written constraint, not an absolute theorem covering noisy punctuation or every possible continuation.** In H-ONLY, `The H (beside the L) who …`, the parenthetical closes before the relative clause resumes the outer noun phrase. The ordinary integrated reading makes H the antecedent; taking the exterior relative as a continuation modifying L inside the closed parenthetical would require departing from that conventional integration. In L-ONLY, `(Beside the H) the L who …`, the initial locative parenthetical closes before the overt noun phrase headed by L. H is not an ordinary alternative antecedent for the following integrated relative.

   These are defensible external grammatical constraints for the nominated subject-relative completions. They are not guarantees about what the checkpoint represents, how it treats parentheses, or whether it assigns probability to nonstandard/disfluent sequences. Do not describe success as proving that the model implemented a grammatical parenthetical barrier.

   L-ONLY also changes the larger structure: H becomes part of a fronted locative adjunct, rather than the higher noun in the original nested `of` phrase. The H/L labels therefore consistently identify **nominated noun slots**, but clean-context classification can reflect different templates rather than an attachment representation that transfers unchanged. This applies to all 64 L-ONLY rows and, as a template-comparison threat, to all 128 clear rows.

4. **The lexical material supplies no identified fatal count, reference or number anomaly.** All actual head nouns readily denote people, and literal person-reference `who` is available throughout. Their relevant singular/plural forms are count forms, including `secretaries` and `coaches`. The actual rows do not introduce a collective noun such as *committee*, an overt possessive agreement controller, or a mass/count alternation that defeats the nominated number.

   All number combinations in the four actual AMB groups are plausible. A brother can be brother to several pilots; students can have one or several painters as teachers; a swimmer can have several coaches; farmers can share or have multiple advisers. These possibilities do not require a strained collective-number interpretation. The words *coach* and *pilot* have nonhuman senses, but the person-relative context and paired occupations support the intended human senses; this is not a reason to exclude their rows.

   Some `of` relations are more idiomatic than others—*advisor to* may be preferred over *advisor of*, for example—but `advisor of the farmer(s)` remains interpretable under either attachment. No one actual AMB row warrants replacement on that ground. The daughter/colonel and grandson/captain groups have **no rendered AMB rows**, so hypothetical kinship difficulties in unrendered `of` combinations are not defects in this ledger.

The 16 AMB row IDs receiving the favorable plausibility judgment are:

- `brother-pilot:ambiguous:SS`, `brother-pilot:ambiguous:SP`, `brother-pilot:ambiguous:PS`, `brother-pilot:ambiguous:PP`
- `student-painter:ambiguous:SS`, `student-painter:ambiguous:SP`, `student-painter:ambiguous:PS`, `student-painter:ambiguous:PP`
- `coach-swimmer:ambiguous:SS`, `coach-swimmer:ambiguous:SP`, `coach-swimmer:ambiguous:PS`, `coach-swimmer:ambiguous:PP`
- `advisor-farmer:ambiguous:SS`, `advisor-farmer:ambiguous:SP`, `advisor-farmer:ambiguous:PS`, `advisor-farmer:ambiguous:PP`

SS and PP permit both attachments but cannot distinguish them through grammatical number alone. SP and PS supply the diagnostic disagreement. The four-cell analysis properly retains both sorts.

All prefixes are intentionally incomplete. H-ONLY and L-ONLY are marked as ordinary prose because of the parentheses and fronting, but can be continued into grammatical sentences with a subject relative followed by a main predicate. Their incompleteness at `who` does not itself invalidate the intended boundary measurement. No completed sentence was supplied as early-state evidence.

The material therefore supports the stated bounded development question: whether edits alter noun-number use while respecting these conventional clear-context constraints. It does not supply natural-attachment validation. No substantive material correction is required, and no additional benchmark or stimulus search is recommended by this review.

I independently reconstructed the rendered ledger from the authored JSON using only Python standard-library JSON/string/count operations, without importing or executing `pilot/routing/plan.py`. Results:

- 144/144 rows matched the independently reconstructed ID, prefix and external-controller field, with zero mismatches.
- There were 144 distinct IDs and 144 distinct prefixes.
- Context counts were 64 H-ONLY, 64 L-ONLY and 16 AMB.
- Each number cell had 36 rows.
- Each of the first 12 groups had eight rows; each evaluation group had 12.
- These are deterministic file checks, with no sampling uncertainty or chance baseline.

Reviewer: fresh Codex agent `/root/routing_material_review`, 30 November 2026, applying `.agents/skills/introspection-review/SKILL.md`. Initial observed HEAD was `788aff04fefbdf80664fac09bc987a25866f8859`; final observed HEAD was `1a3f4ed3fd501aeff43af4b095a4ec3da3949ebc`, with empty final `git status --short`. The investigator’s intervening preservation commit did not change the four held-stable review targets, which I rehashed at the end.

| Reviewed artifact | SHA256 |
|---|---|
| Development draft | `4f5e04099346dad58c2bf51559c0e6519d56ada8477b473136558f62274456b1` |
| Authored material JSON | `c08217019410cbefd1c715029cc0408cb1c2eb8985c2dc559c47dc0846f8995f` |
| `pilot/routing/plan.py`—identity only; not executed | `9e1525fc0a9cc5154e5f09394084b0676c1a76f9b74dc46557b30c0097e8ac83` |
| Rendered ledger | `fa6088cf9943c99c9b03df8aaf3aefe3178e444cfd3073a9ff6b278c7e649ca7` |
| Case | `af5c3eacb364f85f3ed7f9e4fe25ebeba8497da582ac737ae1dda119f7b35ef1` |
| Earlier case-review archive | `ac9bb798e84f9caddf8e87d6285a5ba9b8ffaf57697fda74c1b143ed7fe29cf2` |
| Review skill | `1b5d7957434410fbe00b97d3258487709b691a01c66a05c9dc435c78dddcf422` |
| AGENTS | `336bb6b8f4c4f9c40939060b29e67105bc5fdeaebdcd8e55c5e7fd5edb6d0b10` |
| README | `d571c46dab5f2f9483b93aa6574d9c5b0bd0406e1fa9fa77874fcd2a41dd3017` |
| Study design | `69b5619e0921b38dbd4e74cbc1a1389868439b88e37f9ebc900e92b33726cda0` |
| Plan at initial inspection | `df8eb21aa1e6e202dd4f65386e6503d518771afb1445f09555d2890c7153a2c3` |
| Decisions at inspection | `8b036b8bb92fae32c9c480967e79ab87b580fa7818cfe079b2d8af7ebeda7bdc` |

The newline-joined UTF-8 sequence of `id + " | " + prefix`, in rendered row order and without a final newline, had SHA256 `ab4b9d6dc2941b8919eb5073e9a6d0832fa1b4da888e39cafa5ca913a6074825`.

Read-only commands used were `Get-Content` on the skill, AGENTS, README, study design, plan, decisions, case, case-review archive, development draft and the two material JSON files; `Get-FileHash -Algorithm SHA256`; `git rev-parse HEAD`; `git status --short`; and a Python stdin script importing only `collections`, `hashlib`, `json` and `pathlib`. The script reconstructed the expected templates with `str.format`, checked row IDs/prefixes/controllers, counted contexts/cells/groups/uniqueness and hashed the inspected bytes. All 144 human-readable rows were printed and inspected. No file was written, tokenizer/model loaded, fitting performed, author code executed, asset downloaded, sealed material accessed or external communication made.

The investigator’s later tokenizer-only results were received as a preservation/status message. I did not independently reproduce them and do not include them as evidence from this semantic review. The complete initial task prompt and that subsequent message should be preserved verbatim with this complete response and the tool-command transcript during the separately authorized archival step.
<!-- END ORIGINAL REVIEWER FINAL RESPONSE -->

## Literal reconstruction/check commands

These commands are copied from the original review tool transcript. The first prints every rendered row for human inspection; the second contains the complete independent reconstruction/count/hash script. No repository source was imported or executed.

```powershell
$m = Get-Content -Raw D:/ic-data/causal-role-routing-v1-design/rendered-material.json | ConvertFrom-Json; $m.rows | ForEach-Object { '{0} | {1} | {2}' -f $_.id,$_.prefix,$_.external_controller }; $m.rows | Group-Object partition,context | Select-Object Name,Count; Get-Content docs/reviews/causal-role-routing-case-v1.md | Select-Object -Skip 45 -First 125; Get-Content docs/plan.md -First 36
```

```powershell
@'
import collections, hashlib, json
from pathlib import Path
root = Path('D:/introspective-correlates')
paths = ['.agents/skills/introspection-review/SKILL.md','AGENTS.md','README.md','docs/study-design.md','docs/plan.md','docs/decisions.md','docs/causal-role-routing-case-v1.md','docs/reviews/causal-role-routing-case-v1.md','docs/causal-role-routing-development-v1.md','pilot/routing/material-v1.json','pilot/routing/plan.py']
for rel in paths:
    print(rel, hashlib.sha256((root/rel).read_bytes()).hexdigest())
p = Path('D:/ic-data/causal-role-routing-v1-design/rendered-material.json')
print(str(p), hashlib.sha256(p.read_bytes()).hexdigest())
a=json.loads((root/'pilot/routing/material-v1.json').read_text())
r=json.loads(p.read_text())
rows=r['rows']; groups={g['id']:g for g in a['groups']}; expected=[]; mismatches=[]
for g in a['groups']:
    contexts=['ambiguous','higher_only','lower_only'] if g['partition']=='evaluation' else ['higher_only','lower_only']
    for context in contexts:
        for cell in ['SS','SP','PS','PP']:
            H=g['H'][cell[0]=='P'];L=g['L'][cell[1]=='P']
            expected.append((g['id']+':'+context+':'+cell, a['contexts'][context].format(H=H,L=L)))
for row,(rid,prefix) in zip(rows,expected):
    if (row['id'],row['prefix'])!=(rid,prefix): mismatches.append(row['id'])
    if row['external_controller'] != {'ambiguous':None,'higher_only':'H','lower_only':'L'}[row['context']]: mismatches.append(row['id']+':label')
print('row_count',len(rows),'expected',len(expected),'unique_ids',len({x['id'] for x in rows}),'unique_prefixes',len({x['prefix'] for x in rows}),'mismatches',mismatches)
print('contexts',dict(collections.Counter(x['context'] for x in rows)))
print('cells',dict(collections.Counter(x['cell'] for x in rows)))
print('groups',dict(collections.Counter(x['group'] for x in rows)))
print('readable_prefix_hash',hashlib.sha256('\n'.join(x['id']+' | '+x['prefix'] for x in rows).encode()).hexdigest())
'@ | python -
git rev-parse HEAD
git status --short
Get-Content docs/plan.md | Select-Object -Skip 34 -First 12
```

Observed reconstruction output, excluding the separately tabulated file hashes:

```text
row_count 144 expected 144 unique_ids 144 unique_prefixes 144 mismatches []
contexts {'higher_only': 64, 'lower_only': 64, 'ambiguous': 16}
cells {'SS': 36, 'SP': 36, 'PS': 36, 'PP': 36}
groups {'assistant-manager': 8, 'daughter-colonel': 8, 'friend-artist': 8, 'colleague-architect': 8, 'grandson-captain': 8, 'secretary-professor': 8, 'trainee-engineer': 8, 'employee-accountant': 8, 'cousin-teacher': 8, 'neighbor-doctor': 8, 'partner-merchant': 8, 'supervisor-driver': 8, 'brother-pilot': 12, 'student-painter': 12, 'coach-swimmer': 12, 'advisor-farmer': 12}
readable_prefix_hash ab4b9d6dc2941b8919eb5073e9a6d0832fa1b4da888e39cafa5ca913a6074825
```

The original final identity check was:

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'docs/causal-role-routing-development-v1.md','pilot/routing/material-v1.json','pilot/routing/plan.py','D:/ic-data/causal-role-routing-v1-design/rendered-material.json' | Format-List Path,Hash
git rev-parse HEAD
git status --short
```

It reproduced the four held-stable hashes, HEAD `1a3f4ed3fd501aeff43af4b095a4ec3da3949ebc` and empty status. The later untracked `score.py` at archive start is preserved as a distinct observation, not silently included in reviewed scope.

## Investigator answers and disposition, supplied verbatim

```text
Accept no substantive material correction and all four limits. Both parenthetical controls challenge one fixed first/last selector, while unparenthesized-noun selection predicts128/128 labels and remains compatible. At who the observation is conditional immediate subject-relative agreement, not exhaustive parse truth. All128clear rows and all144conditional continuations retain these limits, no exclusions; H/L are nominated slots across different clear templates, not proof of unchanged latent attachment. Keep the exactmaterial and protocol scientific criteria; add explicit dated limitation/disposition to the protocol only after your archive, without inherited review approval. Preserve no natural-attachment/history/report qualification and continue actual-path implementation/control/instrument criticism.
```

These are supplied investigator answers, not independent review of later protocol wording, implementation, controls or results. The archive performs no new substantive evaluation and changes no material, criterion or protocol.

