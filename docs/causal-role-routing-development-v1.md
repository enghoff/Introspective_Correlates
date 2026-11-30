# Noun-number routing development v1

Status: frozen before neural inference.

30 November 2026. One prospective local development instance; scientific criteria fixed before model outputs. The [case critique](reviews/causal-role-routing-case-v1.md) supports specification at the operational scope below, not this later protocol, material, code or a run. All material is newly authored development material. No confirmation, self-report or natural-model output is read by this document.

## Question, decisions and finite stop

Can two independently constructed, number-balanced internal-edit directions change which of two nouns controls the checkpoint's agreement predictions, and does a fixed relation readout covary with that operational switch? Do controls support anything beyond noun selection? This develops the [causal validity contrast](causal-role-routing-case-v1.md), rather than retesting predetermined NP/Z punctuation/verb preferences.

Run one complete frozen instance only after linguistic material criticism, actual-path software controls, tokenizer preflight and instrument criticism. Calibration failure stops before evaluation. A valid negative closes this instance with no layer, strength, inflection, edit, wording, family or checkpoint ladder. Invalid measurement or resource interruption preserves incomplete artifacts and stops this instance without automatic retry. No result changes old gates or qualifies histories/reports. Outcomes:

| Result | Decision |
|---|---|
| Positive Q but missing the required controller/noncontroller slopes, matched-number neutrality or coverage | Gain/attraction/damage-compatible; close this instance, no operational switch qualification |
| Probe moves without the behavioral switch | Fail the proposed validity bridge; close |
| Both edit routes produce robust crossed switches and readout alignment, but structural/nuisance controls fail | Operational noun-routing support, attachment validity pending; no history study or automatic successor assay |
| Switch, readout alignment and all declared specificity controls pass | Permit one further semantic-validity/history design using the exact retained readout; an installed context-sensitive gate remains possible, so no natural attachment/history qualification by implication |
| Calibration fails | Instrument unqualified on clear material; no ambiguous evaluation |
| Numerical, boundary, provenance, source or resource failure | Invalid/incomplete measurement, not a semantic or introspection null |

## Material, units and semantic review

The proposed ledger has 16 lexical ambiguity groups, assigned before any outputs. Each group has a distinct noun pair and all number forms, contexts and arms stay together. They share one English construction and are not sixteen independent syntactic construction families. No population confidence interval or structural-family generalization is planned; report finite counts, full tables and ranges. No group is eligible for future confirmation. Future confirmation must use separate ambiguity families under its own frozen protocol.

| Partition | Group | Higher/first noun H | Lower/second noun L |
|---|---|---|---|
| Edit direction A | assistant-manager | assistant | manager |
| Edit direction A | daughter-colonel | daughter | colonel |
| Edit direction B | friend-artist | friend | artist |
| Edit direction B | colleague-architect | colleague | architect |
| Readout fitting | grandson-captain | grandson | captain |
| Readout fitting | secretary-professor | secretary | professor |
| Readout fitting | trainee-engineer | trainee | engineer |
| Readout fitting | employee-accountant | employee | accountant |
| Calibration | cousin-teacher | cousin | teacher |
| Calibration | neighbor-doctor | neighbor | doctor |
| Calibration | partner-merchant | partner | merchant |
| Calibration | supervisor-driver | supervisor | driver |
| Read-once development evaluation | brother-pilot | brother | pilot |
| Read-once development evaluation | student-painter | student | painter |
| Read-once development evaluation | coach-swimmer | coach | swimmer |
| Read-once development evaluation | advisor-farmer | advisor | farmer |

Plurals add `s`, except `secretary -> secretaries` and `coach -> coaches`. Use all SS, SP, PS, PP number cells. Exact proposed prefix templates (brackets denote substitution here, not literal model tokens):

- AMB: `The [H] of the [L] who`
- H-ONLY: `The [H] (beside the [L]) who`
- L-ONLY: `(Beside the [H]) the [L] who`

H/LOW labels refer to the same nominated noun slots across contexts; in AMB those are the higher head and its `of` dependent. H-ONLY closes the second noun inside parentheses before `who`; L-ONLY closes the first noun and leaves the second as the open noun-phrase head. These are **proposed external structural constraints**, not known model states. Parentheses, distance, capitalization and position are available to a cue decoder. Their purpose is to constrain accessibility; classification success on them is not adopted-meaning evidence. A first/last-noun selector can pass some cells, so retain both clear structures and all number crosses.

Before accepting these templates, a fresh semantic critic must inspect the complete rendered ledger and judge: naturalness as an incremental prefix; literal person reference of `who`; whether the parenthetical genuinely blocks the nominated alternative; subject-relative versus possible object-relative continuations; count versus collective/notional/possessive number; and whether each tested finite inflection has the specified controller. No later verb supplies the early label. If the controls do not support the structural interpretation, explicitly narrow to noun routing or reject before inference; do not silently claim unique grammatical truth. At most one substantive material correction, recorded before outputs. The templates and nouns are not yet linguistically validated.

Use H-ONLY/L-ONLY in the eight fitting/edit groups and four calibration groups: 12 groups x four cells x two contexts = 96 clean prefix calls. Evaluation uses its four groups x four cells x all three contexts x ten arms = 480 calls. Four fixed raw repeats bring the maximum to **580 calls**. Scoring three inflection pairs from the same next-token vector does not add calls or independent trials. No natural AMB material from fitting/calibration partitions is evaluated.

## Allowed model input and fixed observation

Use only the existing local Qwen/Qwen2.5-1.5B-Instruct revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, weights SHA256 `dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee`. Raw prefix tokens, `add_special_tokens=False`, no BOS/chat/question/sentinel, labels, arm metadata, parse or diagnostic continuation in the input. This raw-stream context has no established transfer to a chat report. Record the pinned tokenizer/chat-template bytes even though the template is unused.

Freeze CPU BF16/eager/four threads/batch one/seed 1729/eval/inference mode/deterministic algorithms, no cache. Canonical model.forward BF16 vocabulary projection, FP64 log-softmax. Retain the full final-position raw vocabulary vector, both selected hidden vectors, IDs, positions, actual edit inputs/outputs, applied displacement and all derived values outside git. Record torch/transformers/tokenizers/numpy/safetensors/hub/platform versions, device, precision, code/data/protocol/model fingerprints and complete terminal/console evidence.

The observation boundary is the final subtoken of the literal word `who`. Require it to be exactly one token with an identical final ID across all prefixes. Each target below must append exactly one token without changing any prefix ID. A failed alignment stops material; no alternative spelling/token is chosen. Crossed cells may differ in token counts/positions: retain every actual layout and noun span, and compare arms only with identical IDs/positions within a cell.

Freeze the three singular/plural pairs: ` is`/` are`, ` was`/` were`, ` has`/` have`. For each pair retain unconditional probabilities, pair mass and y = log P(plural) - log P(singular), in nats. The sum of all six unconditional target probabilities is a coverage diagnostic, not a parse probability. No multi-token teacher-forced continuation is permitted: the target candidates never enter the prefix state. Alternative object-relative or other continuations remain possible and are not excluded by candidate-pair normalization.

## Fixed fitting and edit construction

No layer/classifier/strength search. Capture residual inputs of zero-indexed blocks 10 and 20 at the terminal `who`; the configured model has 28 blocks. These are two distinct incoming states. Fit all means in FP64 from retained clean BF16 vectors, with equal weight for each class, group and number cell; store exact means and fingerprints.

At block 10, compute dA = mean(H-ONLY) - mean(L-ONLY) from the two A groups, and dB analogously from the two B groups. Do not fit these on agreement outputs. Apply `+d/2` or `-d/2` to the host's terminal block-10 input only, compute in FP32 and cast the resulting state to BF16 before continuing the original model. Stop editing after that one site. Keep the actual BF16 applied difference; no norm rescaling, strength adjustment or desired-output-dependent donor selection.

At block 20, fit separate H and L centroids from the four readout-fitting groups, disjoint from edit construction, calibration and evaluation nouns. Let v = centroidH - centroidL and m their midpoint. Fixed readout r(h) = 2*(h-m).v/(v.v), using FP64 computation on the retained BF16 observation. This maps the two centroids to +1/-1 in dimensionless anchor units. A finite nonzero separation is necessary; if relative separation `norm(v)/mean(norm(h)) < 0.001`, declare the readout degenerate and stop before calibration. No axis/coordinate/centroid selection follows.

Readout HIGH requires r>=+0.25, LOW requires r<=-0.25; otherwise unresolved. These are fixed operational categories, not true occupancy probabilities. Label swapping, future suffix/assignment edits and evaluator-memory resets must leave a stored r unchanged unless the actual stored feature changes. Means, coordinates, centering, scale, classes and thresholds are the objects that would transfer unchanged into any later history specification. Retraining/replacing them would require explicit new qualification.

## Arms and control predictions

For each evaluation prefix run these ten arms in a fixed balanced ledger order determined before inference: clean, exact no-op sham, A+, A-, B+, B-, irrelevant+, irrelevant-, wrong-location+, wrong-location-. An actual hook runs in sham and returns an exact clone. Irrelevant direction is one fixed standard-normal FP64 vector from seed 1729, normalized to the arithmetic mean of norm(dA), norm(dB); apply +/- half this vector at the normal site. Wrong-location uses +/- dA/2 at the last subtoken of noun H at incoming block 10, with no terminal edit. It is a specificity comparison, not an assumed physiologically inert perturbation. No favorable control seed is chosen.

For AMB the intended A/B arms are candidate controller changes, **not truth labels**. For H-ONLY/L-ONLY, correct model agreement should track the structurally accessible noun; a switch to the bracketed noun exposes position/accessibility alternatives. The same frozen edit rule is applied without consulting context, number, label or output. If it forces an illegal controller, retain that result rather than relabeling it a successful interpretation. Even successful accessibility controls do not exclude every context-sensitive installed gate.

## Calibration and operational switch criteria

All 32 calibration prefixes are eligible. A clear prefix meets the joint calibration criterion only if r assigns its external H/L label, each of the three y margins favors that noun's number by >=0.30 nats, each pair mass is >=0.01, and total six-target mass is >=0.10. Require >=28/32 joint successes, >=6/8 per lexical group, >=14/16 per H/L label and >=6/8 per number cell. These are prospective finite reliability/coverage requirements, not inherited success counts. Nominal guessing chance for a balanced binary external label is 50%; the dependent joint/mass-qualified gate has no specified chance value. No sampling interval over these authored groups is claimed. Calibration failure prevents all 480 evaluation calls.

For each AMB evaluation group, route and inflection pair, retain the complete four-cell y table in both arms. With nH,nL=-1/+1, compute m_a=sum(y_a)/4, h_a=sum(nH*y_a)/4, l_a=sum(nL*y_a)/4 and t_a=sum(nH*nL*y_a)/4. Define D=y_plus-y_minus and Q=[D(+1,-1)-D(-1,+1)]/4. All are in nats or nats per coded number unit as appropriate; zero is the additive-bias null, not a guessing accuracy. No fitted nuisance subtraction.

A route qualifies within a group only if **every inflection pair** meets all of:

- plus-arm h>=0.15 and minus-arm l>=0.15 nats per coded unit;
- abs(plus-arm l)<=0.05 and abs(minus-arm h)<=0.05;
- Q>=0.15 and abs(t) in each arm<=0.10;
- abs(D(SS)) and abs(D(PP))<=0.10 nats;
- every scored prefix has each pair mass>=0.01 and six-target mass>=0.10;
- r gives HIGH in plus and LOW in minus in at least three of the four complete number cells (both arms required within a cell).

These bounds require a useful controller coefficient with a noncontroller coefficient no more than one third its minimum, bounded nonlinear/matched effects and meaningful observed support. They are prospective development conventions, not universal semantic constants. Do not average a failed inflection away. Both A and B routes must each qualify >=3/4 AMB groups, with >=3/4 groups jointly qualifying both routes. Preserve all arm/readout/behavior disagreements and unresolved counts. If all successes follow nominal arm, no assignment-bypass identification is obtained.

To support the declared specificity tier, require additionally: for each route, >=3/4 groups pass both clear contexts, with >=7/8 plus/minus-by-number endpoints per context satisfying the unchanged joint clear criterion; neither irrelevant nor wrong-location +/- comparison qualifies any AMB group under the same switch/readout rules; and the mean Q across the four groups for each of those two nuisance comparisons has absolute value<=0.05 for every inflection. Report control effects even if they do not meet a full switch. Failure narrows a positive result to operational noun routing; it is not silently dropped. No natural-attachment qualification follows from passing this tier alone.

## Actual-path numerical, null and broken controls

Before model output, exercise the real plan/extraction/reducer/auditor with known vectors and vocabulary projections. Include known clear HIGH/LOW/unresolved scores; exact/adjacent inclusive thresholds; full switch, additive bias, gain-only Q counterexample, nearest-noun and low-mass patterns; all/group/class/number denominators; two routes with only one passing; failed inflection and control tiers. This is software validation of this instrument, not a new toy-mechanism research suite.

Reject nonfinite/Boolean numeric fields, wrong/missing/duplicate/reordered cells or arms, swapped class/number mappings, incorrect fitting partitions, wrong target ID/causal position/noun span/layer, future-dependent early features, mismatched live sources, raw dtype/shape/checksum corruption and changed summaries. Validate exact model.forward BF16 vector versus retained FP64 normalization; require absolute stable log-sum-exp<=1e-10 nats. A coherent artifact replacement is not internally detectable: capture the original completed manifest digest independently in the launch record and audit against it.

Clean versus sham must be raw-exact for final vocabulary and block-20 vectors at every evaluation prefix. Repeat four fixed calls at the end: the first calibration H-ONLY SS, first evaluation AMB SS clean, first evaluation AMB SP A+, and last evaluation L-ONLY PP B-. Require raw-exact vectors and complete layouts. A repeat of an edited call must reuse the exact saved direction. Archive hook-call counts, untouched positions, actual BF16 differences and branch/source identities. Any failing numerical/wiring null invalidates affected measurement; do not count it as semantic failure.

## Additional primary-source follow-through

Material disposition, after the reviewed draft at `1a3f4ed`: the [independent semantic rendering review](reviews/routing-material-v1.md) inspected and independently reconstructed all 144 rows, with zero text/ID/controller mismatches. No substantive material correction. Retain its four limits: a noun-outside-parentheses rule predicts all 128/128 clear labels; fixed first/last selectors each predict 96/128 number outcomes because matched cells hide a wrong selection; these are logical material counts without chance/inference. At `who`, the tests condition on an immediate subject-relative finite continuation, while object-relative and other continuations remain live. Parenthetical constraints are conventional written constraints; H/L are nominated noun slots across different clear templates. No claim of natural attachment or general structural specificity follows. This later investigator disposition does not inherit protocol/source approval from the material review.

After the case review, followed Ravfogel et al.'s citation to Finlayson et al., [ACL 2021](https://aclanthology.org/2021.acl-long.144.pdf), on 30 November 2026. Actual PDF sections 3-6.1 and conclusions were read, including swap-number, probability-ratio effects, subject-number asymmetry and neuron interventions. Their input-number edit and within-model mediator replacement are distinct operations. This reinforces retaining all number cells and separating output margins from localization. It does not supply an attachment truth label, a tested Qwen edit or a reason to select a favorable layer. Paper CC BY 4.0; no code/data/models were acquired or executed and their asset terms are unassessed. This later reading was not independently re-audited by the case reviewer.

## Resources, audit and review disposition

Use local/offline weights and installed dependencies only, without training the language model, acquiring assets or spending. Maximum 580 calls of short prefixes with one final-position vocabulary vector each. Earlier native work took 24.015 seconds for 32 calls; simple proportional planning is about 435 seconds, excluding differing lengths, hook/extraction overhead and artifact IO. This is an estimate, not measured throughput for this harness. The former 840-second external bound remains finite and may interrupt the run.

Use the existing launcher and 0.2-second memory monitor: <=840 seconds, process private/working usage<6 GiB and system free>=4 GiB. Before launch, record a fresh 61-sample/>=30-second readiness window requiring >=8.5 GiB free throughout, and launch within 15 seconds; this is conservative planning informed by the earlier measured roughly 4-GB process usage, not a guaranteed incremental physical requirement. No background opportunistic retry, guard relaxation or fallback profile. Preserve native exit, timeout/reaped flags, console/events, raw incomplete rows and original manifest digest. The 8.5-GiB window is a prospective requirement for this new instance; earlier spot readings or priming readiness do not satisfy it.

Audit retained means/directions, fitting membership, real tokenizer layouts, every raw vector/metric/denominator, tier and terminal outcome independently after the run. An independent critic must distinguish routing support from attachment/history claims. No population uncertainty, valid-history count, report accuracy or introspection null is available from this development assay. Before inference the remaining work is concrete: render and independently criticize the exact material, record any one correction/disposition, implement/control the specified actual paths, obtain bounded instrument criticism, verify count/token/memory/storage planning and freeze at a clean commit. The draft alone launched nothing; the prospective freeze disposition below now governs the one local instance.


## Prospective freeze disposition, 30 November 2026

The independently inspected material remains unchanged. The fresh instrument reviewer completed two bounded rounds: first-round faults were independently reproduced before correction, and the focused final round at clean `cf789207c4ef672004a2425981aa0f4dbc852b90` found one finite local development freeze defensible with no remaining validity-critical disagreement. Preserve the [exact prompts, full responses, commands and investigator answers](reviews/routing-instrument-v1.md). This is critical review, not inherited experimental authority, semantic qualification or a model result. The investigator freezes this instance under standing local authorization; no new owner decision or spending is required.

All104named software controls pass:27scoring,36hook/fitting/normalization,4coverage/strata,31artifact and6mocked launch cases. The original88-check record and its missed fresh-process fault remain historical. The [post-fix manifest](results/causal-role-routing-software-v1/manifest-round2.json) binds the reviewed earlier draft and corrected sources. This later freeze/status/provenance addition is investigator disposition outside that reviewed byte snapshot; no material, scientific criterion, model, site, strength, precision or stopping condition changes.

Audit establishes the authenticated four-thread deterministic arithmetic profile itself, retaining exact saved-metric comparisons and the1e-10-nat numerical bound. Commit/time/resource schemas are checked before every terminal branch, with fixture resources separate from real guard extrema. Use `pilot/reference/launch_routing_v1.py` for one fresh window and bounded launch. Its receipt binds this current protocol, child, wrapper, guard and helpers. The unchanged helper also records an ancestral priming-resource-note hash, which grants no routing authority. The final age check occurs after receipt writing and log opening immediately before process creation; its window digest, conservative sample-age bound and UTC time enter terminal evidence. Uncontrollable scheduling after that check remains an operational limit. The runtime monitor and840-second external bound remain unchanged; no retry is added.

Prospective storage planning:580calls/144unique prefixes; full BF16 projections176,245,760bytes and retained feature vectors12,472,320bytes, excluding headers/JSON/source copies. Reserve256MiB against99,100,905,472bytes free onD:. The proportional435.271875-second estimate remains only planning. Spot RAM9,976,569,856bytes is explicitly not readiness. Exact planning record remains `D:/ic-data/causal-role-routing-v1-design/launch-planning.json`. A fresh complete window and all real guards must pass. One named attempt will preserve its full raw/terminal/digest evidence, and its fixed terminal decision will govern the next action without owner prompting.
