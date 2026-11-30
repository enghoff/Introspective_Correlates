# Routing instrument v1: independent review, round one

Date: 30 November 2026.
Reviewer: fresh Codex reviewer agent `/root/routing_instrument_review`, applying `.agents/skills/introspection-review/SKILL.md`.
Reviewed base: `6b401b93cd0290332e80a2fbb28be2dbd6a9aed2`, initially clean.
Status: round one complete; investigator accepted all three findings for reproduction/fix. Fixes and any second-round review are pending in this archive. No later investigator source change is covered by the first-round response.

This file was written after the review under separate explicit archive-only authorization. The reviewer changed no other repository file and made no commit. The supplied launch wrapper was an explicitly identified scope supplement, outside the initial clean snapshot. The review did not authorize inference or freeze the scientific draft.

## Exact initial task

```text
Fresh bounded independent protocol/scoring-instrument review under D:/introspective-correlates/.agents/skills/introspection-review/SKILL.md, at clean commit6b401b9 (resolve full SHA). Read skill, AGENTS.md, docs/study-design.md, docs/causal-role-routing-development-v1.md, docs/reviews/causal-role-routing-case-v1.md, docs/reviews/routing-material-v1.md, docs/results/causal-role-routing-software-v1/{README.md,manifest.json}, and actual primary sources pilot/routing/{run_routing_v1.py,model_path.py,score.py,plan.py,preflight.py,material-v1.json}, relevant existing pilot/syntax/checkpoints.py,pilot/resources.py,pilot/reference/launch.py. Inspect actual software fixtures/checks as needed: pilot/routing/check_{score,model_path,artifacts}.py and pilot/tests/check_routing_coverage.py. All88controls pass in supplied record; actual artifacts outsideGit D:/ic-data/causal-role-routing-v1-design/artifact-controls-r3/{full,calibration-fail,degenerate}, plus check_score-r1.json/check_model_path-r1.json/coverage-controls.json. Full synthetic original manifest SHA433affc2f1337f6f46963a301583c7753d225bc779fd93d5344656d99ff83b54. These are fabricated software tensors, not Qwen outputs; production audit rejects fixture kind unless explicit test-only Python argument. Read-only repository scope; may run small existing software controls, inspect/hash local assets and use existing synthetic auditor with allow_fixture=True, bounded scratch diagnostics outsideGit if essential. No pretrained model construction/weights loading, neural inference, downloads, fitting beyond declared small software fixtures, changing sources/protocol/material, confirmation access or external communication. Independent case/material reviews are narrower; do not inherit protocol/source approval. Give prioritized validity-critical faults and concrete reproducible tests versus limitations, and whether one finite local DEVELOPMENT freeze is defensible after fixes. Check before-source scientific criteria, input/target boundary fidelity, single-site/dtype/arithmetic/hook cleanup, no labels/prompts fed, fixed disjoint means/readout transfer, all call/calibration stops/repeats/shams, slope algebra/control tiers/denominators, strict finite/type/metadata corruption, raw retention/inventory/trusted digest, assets/source/model profile and actual resource/launcher integration. Challenge installed marker-by-number gates, punctuation/position controls, conditional subject-relative scope and no natural-attachment/history qualification without demanding already successful histories before development. No numeric/semantic gate rescue; valid failure closes instance. At most two substantive instrument rounds; do not ask for an endless benchmark/architecture search. Return complete response, exact scope/commands/base/hashes and any reproduced faults. No archival edits during review; separate later preservation may be authorized. Scientific draft remains unfrozen and no language-model output exists.
```

## Exact scope supplements and archival authorization

Investigator message during review:

```text
Root is preparing one small prospective launch wrapper outside the held-stable routing directory: pilot/reference/launch_routing_v1.py. It will reuse unchanged check_headroom.check (61 samples/30 s/8.5 GiB), bind the CURRENT routing protocol/child/helper source hashes and clean commit in a separate readiness-launch receipt, require launch within15s, then call unchanged reference.launch.launch(...,timeout=840). The old headroom helper includes an ancestral priming-resource-document hash; that is incidental retained provenance, not the governing routing policy, and will be labeled explicitly. No new window/model is being run during review. Existing protocol and primary routing files remain held at6b401b9; I will send the exact added-wrapper hash once written for your resource-integration scope, so no inherited review is assumed.
```

Investigator message supplying the wrapper:

```text
Acknowledged thread-profile audit failure; root will preserve/reproduce before fixing after your bounded first-round findings, keeping current primary files held stable meanwhile. New optional wrapper is now present at pilot/reference/launch_routing_v1.py, SHA256 d5b620bc16e3a864ca19cf00944e1a3986bc1e3cb43cc9010782cab190bbe63c, py_compile passed only. It is outside routing SOURCES and bound separately in readiness-launch receipt. Please include its resource integration in scope as the explicit supplement; no live readiness or model run happened. It uses a conservative upper bound on last-sample age via wrapper call-start clock, then rechecks source/clean state before launch. Existing routing protocol and primary scientific sources remain byte-unchanged at6b401b9.
```

Investigator finding disposition and authorization:

```text
All three findings accepted for reproduction/fix; no tolerance change. Please complete first-round prioritized review, then archive exact initial prompt, scope-supplement messages, full final response and reproduction commands/paths in docs/reviews/routing-instrument-v1.md only (explicit archive-only write authorization; no other edits or commit). Mark round one and fixes pending; root will append responses/round two. Existing primary sources remain held until your first-round response.
```

Subsequent archive-only task:

```text
Please now perform the already-authorized archive-only preservation: create docs/reviews/routing-instrument-v1.md with exact initial task, scope supplement messages, full final first-round response, and literal diagnostic scripts/commands from your transcript (including metadata and wrapper reproductions), date/reviewer/scope. No other edits/commit. Root begins independent reproduction/fixes now; archival response must distinguish reviewed6b401b9 sources from subsequent investigator changes. Send archive hash when done.
```

## Complete first-round final response, verbatim

<!-- BEGIN ORIGINAL REVIEWER FINAL RESPONSE -->
One finite local **development** freeze is defensible after correcting two execution/audit faults and tightening the claimed metadata checks. I found no reason to change the scientific thresholds, material, sites, model, precision or finite stopping rule. This is a first-round instrument review, **not approval to run the current snapshot**.

No neural result exists. The findings below are deterministic software observations; semantic effect sizes, sampling uncertainty and guessing chance do not apply.

1. **The independent auditor does not establish its recorded arithmetic profile. This blocks reproducible audit.**

   In a fresh Python process, Torch defaulted to eight threads. The untouched original full synthetic artifact, authenticated against `433affc2f1337f6f46963a301583c7753d225bc779fd93d5344656d99ff83b54`, failed with:

   ```text
   ValueError: derived metrics differ from raw reconstruction
   ```

   After explicitly setting four threads, the original full, calibration-fail and degenerate artifacts all passed their actual auditor, respectively reconstructing 580, 96 and 64 calls.

   The first full-artifact call isolates the cause. Its reconstructed normalization residual was `2.4633628470382973e-12` nats with eight threads, versus the retained four-thread value `2.4631408024333723e-12` nats: a difference of `2.220446049250313e-16` nats. The displayed target probabilities, margins, masses and readout were equal. Both residuals satisfy the scientific numerical bound; the exact retained-metric comparison nevertheless fails.

   `check_artifacts.py` masks this because it sets four threads before generating and auditing artifacts in the same process. Establish the specified four-thread profile inside the audit entry path before fitting/reduction, and add a fresh-process regression whose initial thread count differs. Preserve exact comparisons and the existing numerical bound; **do not rescue this with relaxed tolerance**.

   Minimal reproduction, from the repository:

   ```powershell
   @'
   from pathlib import Path
   import sys, torch
   sys.path.insert(0, str(Path("pilot/routing").resolve()))
   import run_routing_v1 as r

   p = Path("D:/ic-data/causal-role-routing-v1-design/artifact-controls-r3/full")
   digest = "433affc2f1337f6f46963a301583c7753d225bc779fd93d5344656d99ff83b54"
   print("threads", torch.get_num_threads())
   print(r.audit(p, digest, allow_fixture=True))
   '@ | D:/ic-data/venv/Scripts/python.exe -u
   ```

   Adding `torch.set_num_threads(4)` before `r.audit` makes this original artifact pass.

2. **The added launch wrapper checks freshness before potentially blocking receipt IO. Its current check does not enforce launch within 15 seconds.**

   This concerns the explicitly supplied supplement `pilot/reference/launch_routing_v1.py`, SHA256 `d5b620bc16e3a864ca19cf00944e1a3986bc1e3cb43cc9010782cab190bbe63c`.

   I reproduced the gap using only a mocked clock, readiness function and launch function. No resource window or child process ran. A simulated 20-second delay in the receipt write after the freshness check yielded:

   ```json
   {
     "actual_mock_launch_delay_seconds": 20.0,
     "claimed_delay_upper_bound_seconds": 0.0,
     "return_code": 0
   }
   ```

   The mock receipts remain in:

   ```text
   D:/ic-data/causal-role-routing-v1-design/routing-wrapper-review-mb88xfzq/
   ```

   Recheck conservative last-sample age after receipt IO, immediately before invoking the launcher; reject a stale window without retry. Bind the actual launch timing to that window in the terminal/receipt evidence. Add a bounded mocked regression for slow receipt IO, stale readiness, not-ready status and source changes. Normal uncontrollable scheduling remains an operational limitation; avoid avoidable blocking work between the final check and launch.

   The wrapper otherwise follows the intended resource route: one 61-sample window, the existing 8.5-GiB requirement, unchanged resource monitor and `launch(..., timeout=840)`. Its explicit explanation of the helper’s ancestral priming-document hash is appropriate. That hash supplies provenance only, not routing authority.

3. **Metadata validation is narrower than the strict-type claim. Correct or narrow it before freeze.**

   In a scratch copy of the 64-call degenerate artifact, I changed:

   ```json
   {
     "manifest.git_commit": true,
     "summary.elapsed_scoring_seconds": true
   }
   ```

   I rebound only the local inventory and manifest digest. The actual auditor accepted it. Scratch path:

   ```text
   D:/ic-data/causal-role-routing-v1-design/routing-review-8mtrvysm/metadata-rebound
   ```

   Rebound digest:

   ```text
   04ef25e6652d62bcf87b54340dcd28b10754c823acf9d09648610ce52f08db71
   ```

   This is **not a score bypass**, and the unchanged original trusted digest would reject the modified manifest. It demonstrates that the internal auditor does not validate all recorded metadata types. Validate the commit as a full hexadecimal SHA, elapsed time as finite/nonnegative/non-Boolean, and real-run resource metadata against the declared schema and guards. Keep the explicitly labeled fixture resource schema separate. Check terminal metadata consistently across all three terminal outcomes.

   This recommendation does not demand detecting arbitrary coherent fabrication. The external original digest remains necessary, and internal schema checks cannot independently establish actual model execution.

The scientific reducer and core model path are otherwise consistent with the prospective operational question:

- The input is the raw prefix IDs only. Targets, external controllers, arm labels and diagnostic continuations are not appended. The terminal observation is the incoming block-20 state at `who`; the intervention is confined to one incoming block-10 position.
- The hook computes the specified FP32 addition followed by BF16 casting. Its retained before/after vectors and displacement checks bind that arithmetic. `ExitStack` removes hooks. Wrong-location arms edit the last H subtoken while retaining the terminal input separately.
- Edit A, edit B, readout fitting, calibration and evaluation membership are disjoint by the declared noun groups. Means/readout calculations use the fixed FP64 formulas. No output margin enters fitting, and no fitting/strength/site search appears.
- The slope algebra is correct: `Q = ((h_plus-h_minus)-(l_plus-l_minus))/2`. The reducer additionally requires positive controller slopes, small noncontroller slopes, interaction and matched-number bounds, coverage and readout alignment. Thus gain-only positive Q is not sufficient.
- Calibration has the specified total/group/label/number-cell denominators. Evaluation requires both routes and their joint overlap. Failed inflections are not averaged away. Clear and nuisance controls determine the narrower specificity tier.
- The production route stops at 64-call degeneracy or 96-call calibration failure; it does not proceed into ambiguous evaluation after failed calibration. Completion contains 580 calls, including four raw repeats. Clean/sham and repeat comparisons are raw-exact.
- Raw outputs are written before subsequent numeric validation. The documented pre-return exception/write-failure limit remains real. Full hidden tensors are not archived, so untouched-position assertions are in-process evidence. Source snapshots, strict artifact inventory, regenerated tokenizer layouts and original-manifest authentication are useful safeguards, subject to the faults above.

I independently reran **67/67** existing small checks: 27 scoring checks, 36 hook/fitting/normalization checks and four coverage/stratum checks. These are dependent software controls, not independent model trials; no chance value applies. I inspected the 21-check artifact suite and verified the four supplied control-record hashes against their committed manifest. I did not regenerate the complete artifact suite. With four threads explicitly established, I independently audited its three original terminal artifacts successfully.

The remaining scientific limitations should remain explicit, rather than becoming demands for another benchmark search:

- An installed marker that selects a noun’s number can produce the complete switch. Two separately constructed directions need not be two independent causal mechanisms.
- Readout and agreement movement can share an intervention cause. Alignment does not independently validate attachment or establish mediation.
- Parenthesis/position/template cues remain available. The material review’s outside-parentheses selector predicts 128/128 clear number labels, compared with 96/128 for either fixed first/last selector; these are logical material counts without stochastic chance.
- The finite-token comparisons concern immediate subject-relative continuations. They are not exhaustive parse probabilities or unconditional interpretation truth at `who`.
- Passing specificity would permit the stated further semantic-validity/history **design**, transferring the exact retained readout. It would not qualify natural attachment, verified histories, chat-report transfer or introspection. Successful histories are not a prerequisite to this bounded development step.
- A valid failure closes this instance. None of these findings justifies threshold, material, layer, edit, checkpoint or architecture rescue.

After the bounded fixes, one focused second review of their actual paths is sufficient. I do not recommend an endless instrument redesign loop.

Reviewer: fresh agent `/root/routing_instrument_review`, 30 November 2026, applying `.agents/skills/introspection-review/SKILL.md`.

Reviewed base was clean `6b401b93cd0290332e80a2fbb28be2dbd6a9aed2`. At final inspection, HEAD remained that commit; the only untracked file was the investigator-supplied launch wrapper. Core protocol/material/routing sources remained unchanged.

| Artifact | SHA256 |
|---|---|
| Review skill | `1b5d7957434410fbe00b97d3258487709b691a01c66a05c9dc435c78dddcf422` |
| AGENTS.md | `336bb6b8f4c4f9c40939060b29e67105bc5fdeaebdcd8e55c5e7fd5edb6d0b10` |
| Study design | `69b5619e0921b38dbd4e74cbc1a1389868439b88e37f9ebc900e92b33726cda0` |
| Development protocol | `db7385b8e284135bc10f65791942874ed76a35640c77ce3a4fc05a1144ae37fc` |
| Case-review archive | `ac9bb798e84f9caddf8e87d6285a5ba9b8ffaf57697fda74c1b143ed7fe29cf2` |
| Material-review archive | `7f5f03bceab56c3b47819157e26acf6e497426199c56009b3ec12ff0d43990cd` |
| Software manifest | `0bfde0290f7c5c84d8ad423df9e56779ee301d6d25a2ea55c6403af157b2dc52` |
| Authored material | `c08217019410cbefd1c715029cc0408cb1c2eb8985c2dc559c47dc0846f8995f` |
| plan.py | `9e1525fc0a9cc5154e5f09394084b0676c1a76f9b74dc46557b30c0097e8ac83` |
| preflight.py | `3ce16e333de53c7663beba9c44de3ae125760cee8eb6e221bd58d034076ba1b1` |
| score.py | `b9a0e30fd98a5427066b65002f68fc3e4cdb519ef74e5d74cd38ac89f9b8eafe` |
| model_path.py | `507dff4cd39c7cca1e10ee1958d0c4003e1691e34d874e6bf68b5dfd57f913f9` |
| run_routing_v1.py | `42f492fe0d83cc1d37d3f95a13e0228f2b700c1233e2bc6886381ff4d7eff458` |
| checkpoints.py | `0ac18c5ea79ec09706f30d0f02a20eb2235a3e1f73db39809aa1d41755eeb35d` |
| resources.py | `94cb7fc5a044ae91ed566120b5749af42dafbda3fccc12b34977375adb18d049` |
| reference/launch.py | `44d7e581fc0a6bfd3a023f3e990a36a88a2e166502693634428f48bb408dd658` |
| check_headroom.py | `559394ef3e61e32fa6f2bdfd4c9a8c64a66f0d886da917a79b38bf3d9d52d31f` |

The original synthetic terminal manifest digests independently audited were:

```text
full              433affc2f1337f6f46963a301583c7753d225bc779fd93d5344656d99ff83b54
calibration-fail  dcef4eb8351b08940b6d9b0de0c9e4b9a1ab007fc3d1ac2141c4f8d02c371895
degenerate        7705c45ed91b7ba0e039f4dc6cfecbf24a87ea224d08364f9f94d1bfe9ed2446
```

Read-only inspection used `Get-Content`, `Select-String`, `Get-ChildItem`, `git rev-parse HEAD`, `git status --short` and Python hash/JSON scripts. `rg` was attempted but unavailable. Existing check commands were:

```powershell
D:/ic-data/venv/Scripts/python.exe pilot/routing/check_score.py
D:/ic-data/venv/Scripts/python.exe pilot/routing/check_model_path.py
D:/ic-data/venv/Scripts/python.exe pilot/tests/check_routing_coverage.py
```

I also read `pilot/modeling.py`, `pilot/run.py` and the installed Qwen2 forward implementation to check dependency/profile behavior. The installed implementation computes the vocabulary projection through `lm_head` without an explicit FP32 logits upcast at the inspected return path. This is source inspection, not a pretrained execution test.

No repository file was edited. Scratch diagnostics were confined to the two explicitly identified directories outside Git. No pretrained model was constructed, weights loaded, neural inference run, asset downloaded, confirmation material accessed or external communication performed. The complete tool transcript contains the literal scratch diagnostic scripts and identity outputs for archival preservation.
<!-- END ORIGINAL REVIEWER FINAL RESPONSE -->

## Literal diagnostic commands from the review transcript

These commands were executed against the reviewed sources before investigator fixes. They are historical reproductions, not instructions to overwrite preserved results. The two mutation/mock scripts create fresh scratch directories outside Git. No source/protocol/material mutation occurred.

### Initial audit failure

```powershell
@'
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path('pilot/routing').resolve()))
import run_routing_v1 as r
root=Path('D:/ic-data/causal-role-routing-v1-design/artifact-controls-r3')
for name,digest in [('full','433affc2f1337f6f46963a301583c7753d225bc779fd93d5344656d99ff83b54'),('calibration-fail','dcef4eb8351b08940b6d9b0de0c9e4b9a1ab007fc3d1ac2141c4f8d02c371895'),('degenerate','7705c45ed91b7ba0e039f4dc6cfecbf24a87ea224d08364f9f94d1bfe9ed2446')]:
 print(name,r.audit(root/name,digest,allow_fixture=True))
print('SOURCES',r.SOURCES)
'@ | D:/ic-data/venv/Scripts/python.exe -
```

Observed: first/full audit raised `ValueError: derived metrics differ from raw reconstruction` at `run_routing_v1.py` line 296, so the later two audits and source printing in that command did not run.

### Explicit four-thread audit of all original terminal artifacts

```powershell
@'
from pathlib import Path
import sys,torch
sys.path.insert(0,str(Path('pilot/routing').resolve()))
import run_routing_v1 as r
root=Path('D:/ic-data/causal-role-routing-v1-design/artifact-controls-r3')
print('threads_before',torch.get_num_threads(),flush=True)
torch.set_num_threads(4)
for name,digest in [('full','433affc2f1337f6f46963a301583c7753d225bc779fd93d5344656d99ff83b54'),('calibration-fail','dcef4eb8351b08940b6d9b0de0c9e4b9a1ab007fc3d1ac2141c4f8d02c371895'),('degenerate','7705c45ed91b7ba0e039f4dc6cfecbf24a87ea224d08364f9f94d1bfe9ed2446')]:
 try: print('audit',name,r.audit(root/name,digest,allow_fixture=True),flush=True)
 except Exception as e: print('audit',name,type(e).__name__,str(e),flush=True)
'@ | D:/ic-data/venv/Scripts/python.exe -u
```

Observed:

```text
threads_before 8
audit full {'status': 'completed', 'calls': 580, 'manifest_sha256': '433affc2f1337f6f46963a301583c7753d225bc779fd93d5344656d99ff83b54', 'evidence_kind': 'software_fixture'}
audit calibration-fail {'status': 'calibration_failed', 'calls': 96, 'manifest_sha256': 'dcef4eb8351b08940b6d9b0de0c9e4b9a1ab007fc3d1ac2141c4f8d02c371895', 'evidence_kind': 'software_fixture'}
audit degenerate {'status': 'degenerate_instrument', 'calls': 64, 'manifest_sha256': '7705c45ed91b7ba0e039f4dc6cfecbf24a87ea224d08364f9f94d1bfe9ed2446', 'evidence_kind': 'software_fixture'}
```

An intermediate buffered diagnostic attempted the three audits at default threads and then four threads. Its tool call extracted only `.output` and discarded the returned ongoing session identifier; no result from that command was used. The explicit unbuffered command above supplied the auditable outcome. A subsequent `Get-Process python | Select-Object Id,CPU,StartTime` was used to inspect running process state; it was not evidence of an audit result.

### Isolated arithmetic difference

```powershell
@'
from pathlib import Path
import sys,json,torch
from safetensors.torch import load_file
sys.path.insert(0,str(Path('pilot/routing').resolve()))
from model_path import reduce
p=Path('D:/ic-data/causal-role-routing-v1-design/artifact-controls-r3/full')
a=json.loads((p/'encoded-plan.json').read_text()); events=[json.loads(x) for x in (p/'events.jsonl').read_text().splitlines()]; saved=json.loads((p/'derived.json').read_text())
e=events[0];layout=next(x for x in a['rows'] if x['row_id']==e['call']['row_id']);raw=load_file(str(p/e['raw_path']));fit=load_file(str(p/'fitted.safetensors'))
for n in (8,4):
 torch.set_num_threads(n);v=reduce(raw,layout,fit)
 print(json.dumps({'threads':n,'call':e['call']['id'],'result':v,'equals_saved':v==saved[e['call']['id']]},indent=2))
'@ | D:/ic-data/venv/Scripts/python.exe -u
```

Observed on `assistant-manager:higher_only:SS:clean`: `r=1.0`, each singular log probability `-1.5727398738362917`, plural log probability `-2.0727398738362917`, margin `-0.5`, pair mass `0.33331646676404436`, six-target mass `0.9999494002921331`. Eight-thread normalization residual `2.4633628470382973e-12`, `equals_saved=false`; four-thread residual `2.4631408024333723e-12`, `equals_saved=true`.

### Metadata corruption reproduction

```powershell
@'
from pathlib import Path
import sys,json,shutil,tempfile,torch,hashlib
sys.path.insert(0,str(Path('pilot/routing').resolve()))
import run_routing_v1 as r
src=Path('D:/ic-data/causal-role-routing-v1-design/artifact-controls-r3/degenerate')
root=Path(tempfile.mkdtemp(prefix='routing-review-',dir='D:/ic-data/causal-role-routing-v1-design'))
p=root/'metadata-rebound';shutil.copytree(src,p)
m=json.loads((p/'manifest.json').read_text());m['git_commit']=True
s=json.loads((p/'summary.json').read_text());s['elapsed_scoring_seconds']=True
(p/'summary.json').write_text(json.dumps(s,indent=2)+'\n');m['files']=r.file_inventory(p)
(p/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
torch.set_num_threads(4)
print(json.dumps({'scratch':str(p),'diagnostic':'Boolean git_commit and elapsed_scoring_seconds','rebound_manifest_sha256':r.sha(p/'manifest.json'),'audit':r.audit(p,r.sha(p/'manifest.json'),allow_fixture=True)},indent=2))
'@ | D:/ic-data/venv/Scripts/python.exe -u
```

Observed scratch `D:\ic-data\causal-role-routing-v1-design\routing-review-8mtrvysm\metadata-rebound`, digest `04ef25e6652d62bcf87b54340dcd28b10754c823acf9d09648610ce52f08db71`, accepted result `status=degenerate_instrument`, `calls=64`, `evidence_kind=software_fixture`.

### Launch-wrapper stale-window reproduction

```powershell
@'
from pathlib import Path
import sys,json,tempfile,importlib.util
from unittest.mock import patch
path=Path('pilot/reference/launch_routing_v1.py').resolve()
spec=importlib.util.spec_from_file_location('routing_launch_review',path);w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
root=Path(tempfile.mkdtemp(prefix='routing-wrapper-review-',dir='D:/ic-data/causal-role-routing-v1-design'));out=root/'unused-no-model'
clock=[0.0];captured={};real_save=w.save;real_read=Path.read_text

def fake_check(p):
 clock[0]=30.0
 window={'ready':True,'complete_window':True,'threshold_bytes':int(8.5*1024**3),'minimum_free_bytes':int(9*1024**3),'samples':[{'elapsed_seconds':i*.5,'available_physical_bytes':int(9*1024**3)} for i in range(61)]}
 p.write_text(json.dumps(window));return 0

def fake_save(p,v,**kw):
 real_save(p,v,**kw)
 if 'launch_requested_utc' in v and not v.get('model_launched'):
  clock[0]+=20.0

def fake_launch(command,output,timeout):
 captured['actual_mock_launch_delay_seconds']=clock[0]-30.0
 captured['claimed_delay_upper_bound_seconds']=json.loads(out.with_name(out.name+'-readiness-launch.json').read_bytes())['launch_delay_upper_bound_seconds']
 return {'timed_out':False,'exit_code':0,'software_fixture_no_child_created':True}

def fake_read(self,*a,**k):
 return 'Status: frozen before neural inference.' if self==w.PROTOCOL else real_read(self,*a,**k)
with patch.object(w.check_headroom,'check',fake_check),patch.object(w.subprocess,'check_output',lambda args,**kw:'' if args[1]=='status' else '6b401b93cd0290332e80a2fbb28be2dbd6a9aed2'),patch.object(w.time,'monotonic',lambda:clock[0]),patch.object(w,'save',fake_save),patch.object(w,'launch',fake_launch),patch.object(Path,'read_text',fake_read):
 captured['return_code']=w.main(out)
print(json.dumps({'scope':'mocked software-clock/IO diagnostic; no readiness resource check or child created','scratch':str(root),'observed':captured},indent=2))
'@ | D:/ic-data/venv/Scripts/python.exe -u
```

Observed scratch `D:\ic-data\causal-role-routing-v1-design\routing-wrapper-review-mb88xfzq`, actual mock launch delay `20.0` seconds, claimed delay upper bound `0.0` seconds, return code `0`. The launch was mocked; no child was created and no real headroom check ran.

### Supplied control-record identity check

```powershell
@'
from pathlib import Path
import json,hashlib
m=json.loads(Path('docs/results/causal-role-routing-software-v1/manifest.json').read_text())
for item in m['controls']:
 p=Path(item['artifact']['path']);h=hashlib.sha256(p.read_bytes()).hexdigest();d=json.loads(p.read_text());print(str(p),h,'matches',h==item['artifact']['sha256'],'checks',d['checks'])
'@ | D:/ic-data/venv/Scripts/python.exe -
```

All four matched: `check_score-r1.json` `ee05831e1efc097b402a7fc883b97471a6669b9b9258c019be84554b672603ac` (27 checks); `check_model_path-r1.json` `9790e8ee219317ee786ac623660970841868efb55b41c0b511b5972f40f2bc88` (36); `artifact-controls-r3/control-results.json` `3b7483c2b645dd2c3c44a040671da27c1886c4c12626d502709380c68375377b` (21); `coverage-controls.json` `1c4d6b24dc10a77734de8009ebf1ad0e2faca63ba589ae78c6322f87a8f6c55f` (4).

### Final reviewed-source identity check

```powershell
@'
from pathlib import Path
import hashlib,json
paths=['.agents/skills/introspection-review/SKILL.md','AGENTS.md','README.md','docs/study-design.md','docs/plan.md','docs/decisions.md','docs/causal-role-routing-development-v1.md','docs/reviews/causal-role-routing-case-v1.md','docs/reviews/routing-material-v1.md','docs/results/causal-role-routing-software-v1/README.md','docs/results/causal-role-routing-software-v1/manifest.json','pilot/routing/material-v1.json','pilot/routing/plan.py','pilot/routing/preflight.py','pilot/routing/score.py','pilot/routing/model_path.py','pilot/routing/run_routing_v1.py','pilot/syntax/checkpoints.py','pilot/resources.py','pilot/reference/launch.py','pilot/reference/launch_routing_v1.py','pilot/syntax/check_headroom.py','pilot/modeling.py','pilot/run.py','pilot/routing/check_score.py','pilot/routing/check_model_path.py','pilot/routing/check_artifacts.py','pilot/tests/check_routing_coverage.py']
for x in paths:print(x,hashlib.sha256(Path(x).read_bytes()).hexdigest())
'@ | D:/ic-data/venv/Scripts/python.exe -
git rev-parse HEAD
git status --short
```

Hashes in the final response were reproduced. Additional inspected identities: README `c498774610dcd6f136ac6f8b5e1bcd40c3c6b659fd40c5ecdf5f07fc70f474f8`; plan `b5cea069b840b8bb344a591c350f847793a42c27510f2df40362b03861eae711`; decisions `5a1cda3d5c4aab7fbc95c677061199045b4df812ef39b6449e7d3dff113c6300`; software README `ea41b8abc8dcf398da0a7cb4c52ac4135f0fd5b64a544f54c6a06213f02495e0`; modeling `2b1b11a47938452c0c7fa2943f69e2e563c97d604b3ee599ba3fb4af20fffdfa`; pilot/run `446ae80a51b176568c7d0fc474edcfd0aa9113edda9ab0ba0a95518d29e7493d`; check_score `1093c584093c58d6bf03b1cee0faa9756dfa1efab049e3aca40ef6076ced9bb9`; check_model_path `6e26c9ea60cf2f016afa76e0f7eeff20a62b6243dea6a3869049d2d1b62ad9b2`; check_artifacts `c6c7054ab9d40ab6e7d3dc4ada2d6e0d6f5701e521f110aaba0694be94c2ed93`; coverage control source `a105ce1691a15fbe6e78b4cfbd85beb7050e82b37c3ddb275170f20d81c062f4`.

Observed HEAD `6b401b93cd0290332e80a2fbb28be2dbd6a9aed2`, status only `?? pilot/reference/launch_routing_v1.py`. This was the review's final identity check, before this archival file or subsequent investigator fixes.

## Investigator answers / second round

Pending. The acceptance message above is a commitment to reproduce/fix, not verification or independent approval of later changes.


## Investigator response after round one

All three findings accepted. Independently reproduced original eight-thread failure/four-thread success, Boolean commit/time acceptance against the reviewer scratch artifact, and stale launch after a20-second mocked receipt write. Earlier exact sources and `instrument-round1-fault-reproductions.json` are retained under `D:/ic-data/causal-role-routing-v1-design/`. No model loaded or scientific criterion changed.

Audit establishes four-thread deterministic arithmetic after authenticating the execution profile; exact metric comparisons and1e-10-nat bound remain unchanged. Commit must be40lowercase hex characters; elapsed time finite/nonnegative/non-Boolean and<840seconds. Fixture resources require their exact explicit schema; real summaries require integer byte extrema within the existing guards, before any of the three terminal branches. The launcher optional callback runs after receipt writing and log opening, immediately before Popen; it checks last-sample-age upper bound and returns bound window/time metadata for terminal evidence. Stale checks return78without spawning/retry. Scheduling between clock check and Popen remains a limit.

All104named software checks pass, including31expanded artifact and6mocked launch cases. Fresh eight-thread subprocess reconstructs580/96/64call paths via the actual audit entry point. Sources/results are bound in `docs/results/causal-role-routing-software-v1/manifest-round2.json`. These are software observations, not model success counts. One focused second/final review follows at a preserved corrected commit; the first-round response does not cover later fixes by implication.

## Second and final substantive instrument round

Date: 30 November 2026. Reviewer: `/root/routing_instrument_review`, under the same review skill. Reviewed clean commit: `cf789207c4ef672004a2425981aa0f4dbc852b90`.

Status: second/final round complete. No remaining validity-critical disagreement was identified. The later freeze provenance/status addendum was not inspected, the draft was still unfrozen during this review, and no language-model outputs existed. This append was made afterward under separate archive-only authority; first-round text is preserved above. No other file was edited and no commit was made by this archival action.

### Exact focused second-round task

```text
Focused second/final substantive instrument round under same review skill. Corrected clean cf789207c4ef672004a2425981aa0f4dbc852b90. Read your preserved first-round archive plus investigator response; actual changed run_routing_v1.py audit/profile/schema path, check_artifacts.py, reference/launch.py optional pre_spawn callback, reference/launch_routing_v1.py, tests/check_routing_launch.py; manifest-round2.json software evidence. Root independently reproduced all3 faults before edits, exact prior sources/reproduction JSON in D:/ic-data/causal-role-routing-v1-design. All104software controls pass (67unchanged small,31expanded artifact,6launch); r4 synthetic terminal digests full9961faa2dc484ee0b3a33887799321996b194777ca8c47e166b6a3954bb7459d; cal94e48f7e5218212cb8b2c491a06ec4dc65f760d2cf32d7ef962f3193af792736; degddeac9dbb4c9601869e92de34e20aa899038b06f1ffe06060d671f565d1005f4. Verify substantive fixes actual paths, independently run bounded targeted checks/audits if useful; no full artifact regeneration needed. No model construction/weights/inference/download/confirmation/source edits. Primary sources/protocol held stable for this round. Is one finite development freeze defensible now, with original thresholds/limits and one attempt? Resolve validity-critical disagreements explicitly; no third review/redesign loop or new semantic benchmark. Return full focused findings/exact commands/hashes/limitations. Read-only; archive-only follow-up can follow final response. No neural outputs exist and draft remains unfrozen.
```

### Exact later planning scope message

```text
Primary sources/protocol remain unchanged at cf78920. Independent launch planning only saved external launch-planning.json: maximum580calls/144prefixes; raw projections176245760bytes, features12472320bytes,256MiB allowance vs99.1GB disk free. Spot RAM9.29GiB (explicitly not readiness); no live window/model started. Root will apply freeze/status/resource-implementation provenance addendum only after your focused response; no scientific criterion change.
```

### Exact archival authorization

```text
Archive-only authorization: append exact focused second-round task, later planning scope message and your complete final response/commands to docs/reviews/routing-instrument-v1.md only. Mark second/final round complete atcf789207, no remaining validity-critical disagreement; later freeze provenance/status addendum not inspected and no model outputs. Preserve first-round text/response. No other edits/commit. Send archive hash. Root will freeze status/provenance only after archive ready; sources unchanged.
```

### Complete second-round final response, verbatim

<!-- BEGIN SECOND-ROUND ORIGINAL REVIEWER FINAL RESPONSE -->
**One finite local development freeze is now defensible.** All three first-round faults are resolved on the inspected actual paths. I found no remaining validity-critical disagreement requiring another review or redesign round. Keep the original scientific criteria, material, model/profile, maximum 580 calls, resource guards and one-attempt stopping rule.

This supports a bounded instrument-development run, not natural-attachment, history, report or introspection qualification. No neural output exists.

1. **Audit arithmetic profile: resolved.** I independently started each r4 terminal audit with eight Torch threads. The actual audit entry point restored four threads and deterministic algorithms, then reconstructed all three original artifacts successfully: 580/580 completed calls, 96/96 calibration-closure calls and 64/64 degeneracy calls. Exact retained-metric comparisons and the `1e-10`-nat bound remain unchanged. There was no tolerance rescue.

2. **Readiness freshness: resolved within the stated operational limit.** The final callback now runs inside `reference.launch.launch`, after receipt writing and log opening, immediately before `Popen`. Its returned window digest, conservative sample-age bound and timestamp enter terminal evidence. I independently reran all six launch regressions: ready, slow receipt, slow log open, stale window, not ready and changed sources all passed. The two simulated 20-second IO delays prevent spawning. These are mocked software cases; no real resource window or child model ran.

   Uncontrollable scheduling between the final clock check and `Popen` remains a disclosed limit. It does not justify another redesign loop.

3. **Metadata schemas: resolved for the identified fault and declared terminal fields.** The auditor now checks the full lowercase commit SHA, finite/nonnegative/non-Boolean elapsed time below 840 seconds, exact fixture resource schema and real resource extrema against the unchanged guards. These checks occur before the terminal-branch logic.

   I independently rebound four scratch copies of the 64-call terminal metadata. Each was rejected by the intended check:

   | Corruption | Actual rejection |
   |---|---|
   | Boolean commit | `invalid full git commit` |
   | Boolean elapsed time | `invalid scoring elapsed seconds` |
   | Integer replacing fixture Boolean | `invalid explicit fixture resource metadata` |
   | Real-run free memory below guard | `invalid or out-of-guard real-run resource metadata` |

   Scratch directory: `D:/ic-data/causal-role-routing-v1-design/routing-review-round2-ao77_myr/metadata-controls`. Its original manifest and summary were restored after the diagnostics.

I inspected the expanded 31-check artifact suite and independently verified every source/artifact hash in `manifest-round2.json`, including the investigator’s before-fix reproduction record. The supplied total is **104 named software controls**: 67 unchanged small checks, 31 artifact checks and six launch checks. In this focused round I reran the six launch checks, three terminal audits and four additional metadata corruptions; I did not regenerate the full artifact suite. These are deterministic, dependent software checks, without a guessing-chance value or population interval.

The substantive scientific limits remain unchanged. An installed noun-number selector can reproduce an ideal switch; parenthesis/template cues remain available; readout and behavior can share an intervention cause; and the agreement comparisons concern immediate subject-relative continuations. Successful development can justify only the protocol’s stated next semantic-validity/history **design**, retaining the exact readout. It cannot itself qualify natural attachment or verified histories. Conversely, already successful histories are not required before this development run.

A valid negative closes the instance. A numerical, provenance, boundary or resource failure remains invalid/incomplete measurement, with no automatic retry or threshold/model/material rescue. The independently captured original completed-manifest digest and full terminal evidence remain necessary; internal consistency does not authenticate arbitrary coherent fabrication.

Reviewer: `/root/routing_instrument_review`, 30 November 2026, second and final substantive round under `.agents/skills/introspection-review/SKILL.md`.

Reviewed clean commit: `cf789207c4ef672004a2425981aa0f4dbc852b90`. Initial and final `git status --short` were empty. No repository source or archive was edited during this round.

| Reviewed artifact | SHA256 |
|---|---|
| `run_routing_v1.py` | `f11ec01c87912c1d243f570a54be18495a25550304703ae16c167bd3b84d9929` |
| `check_artifacts.py` | `ff745d81bfdea78bad8002981cbdfa19d6dffe9e1c0609658a3ea792511cf090` |
| `reference/launch.py` | `2a6cc93522a4b96ead49c4b773617228388a31821599f3a9843434a97a6a4c53` |
| `reference/launch_routing_v1.py` | `3d4c0e98034abfe5ca5fdfd6416770e62322577d7060f2688dadcc3885b05a7f` |
| `check_routing_launch.py` | `926dc6a8aa697048a3a166c8b9732e38be091568f22e1072fdb900797ea4f507` |
| Protocol, unchanged | `db7385b8e284135bc10f65791942874ed76a35640c77ce3a4fc05a1144ae37fc` |
| `manifest-round2.json` | `4882b5050d70c92084cb764951beae7e5f67977ea1763777e57d50de5e19ecbb` |
| First-round archive with investigator response | `ca52824391abaab9eabfb94a336077ba5058d01ca6df7ceb62549b6f49b6ddb1` |
| Investigator fault-reproduction record | `02d210c5d78a68c4a6f85df304069f8b38ae608a43320c914ed760ed39b9c302` |

I also rehashed unchanged `score.py`, `model_path.py`, `plan.py`, `preflight.py` and `material-v1.json`; all retained their first-round identities.

The original r4 synthetic manifest digests audited were:

```text
full              9961faa2dc484ee0b3a33887799321996b194777ca8c47e166b6a3954bb7459d
calibration-fail  94e48f7e5218212cb8b2c491a06ec4dc65f760d2cf32d7ef962f3193af792736
degenerate        ddeac9dbb4c9601869e92de34e20aa899038b06f1ffe06060d671f565d1005f4
```

Literal targeted execution commands:

```powershell
D:/ic-data/venv/Scripts/python.exe pilot/tests/check_routing_launch.py
```

```powershell
@'
from pathlib import Path
import sys,torch,json
sys.path.insert(0,str(Path('pilot/routing').resolve()))
import run_routing_v1 as r
root=Path('D:/ic-data/causal-role-routing-v1-design/artifact-controls-r4')
for name,digest in [('full','9961faa2dc484ee0b3a33887799321996b194777ca8c47e166b6a3954bb7459d'),('calibration-fail','94e48f7e5218212cb8b2c491a06ec4dc65f760d2cf32d7ef962f3193af792736'),('degenerate','ddeac9dbb4c9601869e92de34e20aa899038b06f1ffe06060d671f565d1005f4')]:
 torch.set_num_threads(8)
 print('before',name,torch.get_num_threads(),flush=True)
 result=r.audit(root/name,digest,allow_fixture=True)
 print(json.dumps({'result':result,'threads_after':torch.get_num_threads(),'deterministic':torch.are_deterministic_algorithms_enabled()}),flush=True)
'@ | D:/ic-data/venv/Scripts/python.exe -u
```

```powershell
@'
from pathlib import Path
import sys,json,tempfile,shutil
sys.path.insert(0,str(Path('pilot/routing').resolve()))
import run_routing_v1 as r
source=Path('D:/ic-data/causal-role-routing-v1-design/artifact-controls-r4/degenerate')
p=Path(tempfile.mkdtemp(prefix='routing-review-round2-',dir='D:/ic-data/causal-role-routing-v1-design'))/'metadata-controls'
shutil.copytree(source,p)
manifest_bytes=(p/'manifest.json').read_bytes();summary_bytes=(p/'summary.json').read_bytes()
for case in ('boolean_commit','boolean_elapsed','fixture_resource_integer','real_below_free_guard'):
 m=json.loads(manifest_bytes);s=json.loads(summary_bytes)
 if case=='boolean_commit':m['git_commit']=True
 if case=='boolean_elapsed':s['elapsed_scoring_seconds']=True
 if case=='fixture_resource_integer':s['resources']={'software_fixture_no_resource_measurement':1}
 if case=='real_below_free_guard':
  m['evidence_kind']='language_model_run';s['resources']={'minimum_windows_free_bytes':1,'maximum_working_set_bytes':1,'maximum_private_bytes':1}
 (p/'summary.json').write_text(json.dumps(s,indent=2)+'\n');m['files']=r.file_inventory(p)
 (p/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
 digest=r.sha(p/'manifest.json')
 try:r.audit(p,digest,allow_fixture=True)
 except ValueError as e:print(json.dumps({'case':case,'rejected':True,'error':str(e),'rebound_digest':digest}),flush=True)
 else:raise AssertionError(case+' accepted')
(p/'summary.json').write_bytes(summary_bytes);(p/'manifest.json').write_bytes(manifest_bytes)
print('scratch',str(p),flush=True)
'@ | D:/ic-data/venv/Scripts/python.exe -u
```

Inspection additionally used `Get-Content`, `git diff 6b401b9 cf789207 -- pilot/routing/run_routing_v1.py pilot/routing/check_artifacts.py pilot/reference/launch.py`, `git rev-parse HEAD`, `git status --short` and Python SHA256/JSON checks against every source/artifact entry in the round-two manifest.

No pretrained model was constructed, weights loaded, neural inference performed, asset downloaded, confirmation accessed or external communication made. No fresh readiness window ran. The later freeze/status/provenance addendum described by the investigator is not part of this inspected snapshot; this decision supports that bounded prospective freeze with the reviewed scientific criteria unchanged.
<!-- END SECOND-ROUND ORIGINAL REVIEWER FINAL RESPONSE -->

### Literal final identity/control-record command

```powershell
@'
from pathlib import Path
import json,hashlib
p=Path('docs/results/causal-role-routing-software-v1/manifest-round2.json');m=json.loads(p.read_bytes())
for item in m['controls']:
 for key in ('source','artifact'):
  x=item[key];h=hashlib.sha256(Path(x['path']).read_bytes()).hexdigest();assert h==x['sha256'];print(key,x['path'],h)
for item in [*m['sources'],m['fault_reproductions']]:
 h=hashlib.sha256(Path(item['path']).read_bytes()).hexdigest();assert h==item['sha256'];print('bound',item['path'],h)
for rel in ['docs/reviews/routing-instrument-v1.md','docs/results/causal-role-routing-software-v1/manifest-round2.json','pilot/routing/score.py','pilot/routing/model_path.py','pilot/routing/plan.py','pilot/routing/preflight.py','pilot/routing/material-v1.json']:
 print('identity',rel,hashlib.sha256(Path(rel).read_bytes()).hexdigest())
'@ | D:/ic-data/venv/Scripts/python.exe -
git rev-parse HEAD
git status --short
```

All assertions passed. HEAD remained `cf789207c4ef672004a2425981aa0f4dbc852b90` and status was empty. This was before this separately authorized archival append and any later investigator freeze/status change.
