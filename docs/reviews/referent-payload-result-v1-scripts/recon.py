"""Independent raw reconstruction of the referent/payload calibration gate.

Uses only: material-v1.json, tokenizer.json (tokenizers lib), raw/*.safetensors,
fitted.safetensors (compared against own refit). Does not import the study's code.
"""
import hashlib, json, math, sys
from itertools import product
from pathlib import Path
import numpy as np
from safetensors.numpy import load_file as np_load  # numpy cannot hold bf16; use torch instead
import torch
from safetensors.torch import load_file
from tokenizers import Tokenizer

OUT = Path("D:/ic-data/referent-payload-v1-qwen15-resource2")
MAT = Path("D:/introspective-correlates/pilot/referent/material-v1.json")
TOK = Path("D:/ic-data/qwen-1.5b-instruct/tokenizer.json")
TEMPLATE = "It happened like this: {a} had a {ca} badge. {b} had a {cb} badge. {s} waited"
SUFFIX = [". His badge was", ". The person who waited had a badge that was"]

mat = json.loads(MAT.read_text())
tok = Tokenizer.from_file(str(TOK))
red_ids = tok.encode(" red", add_special_tokens=False).ids
blue_ids = tok.encode(" blue", add_special_tokens=False).ids
waited_ids = tok.encode(" waited", add_special_tokens=False).ids
print("token ids red/blue/waited", red_ids, blue_ids, waited_ids,
      [tok.id_to_token(i) for i in red_ids + blue_ids + waited_ids])
assert len(red_ids) == len(blue_ids) == len(waited_ids) == 1
RED, BLUE = red_ids[0], blue_ids[0]
print("tokenizer vocab size", tok.get_vocab_size(with_added_tokens=True))

def rows_for(partition):
    out = []
    for g in mat["groups"]:
        if g["partition"] != partition:
            continue
        E = g["entities"]
        for o, h, i in product((0, 1), repeat=3):
            first, second = E[o], E[1 - o]
            red_person = E[h]
            col = lambda p: "red" if p == red_person else "blue"
            subj = E[i]
            out.append(dict(g=g["id"], o=o, h=h, i=i,
                            text=TEMPLATE.format(a=first, ca=col(first), b=second, cb=col(second), s=subj),
                            cls="FIRST" if subj == first else "SECOND",
                            expected="red" if subj == red_person else "blue",
                            first_color=col(first), second_color=col(second)))
    return out

fit_rows, cal_rows = rows_for("fit"), rows_for("calibration")
# Independent call order from protocol line 98: groups lexical, O_H,H,i; then cal prefixes; then cal diagnostics x suffix
order = [("fit", r, None) for r in fit_rows] + [("calp", r, None) for r in cal_rows] + \
        [("cald", r, s) for r in cal_rows for s in (0, 1)]
assert len(order) == 128

# Cross-check identity with retained event descriptors (descriptor only; scoring uses raw tensors)
events = [json.loads(l) for l in (OUT / "events.jsonl").read_text().splitlines()]
assert len(events) == 128
for k, (ph, r, s) in enumerate(order):
    cid = events[k]["call"]["id"]
    want = f"{r['g']}:clear:o{r['o']}:h{r['h']}:i{r['i']}"
    assert cid.startswith(want), (k, cid, want)
    assert (s is None) == (events[k]["call"]["suffix"] is None) and (s is None or events[k]["call"]["suffix"] == s)
    d = hashlib.sha256((OUT / f"raw/{k:04d}.safetensors").read_bytes()).hexdigest()
    assert d == events[k]["raw_sha256"], k
print("order/identity/raw digests consistent for 128 calls")

# Tokenization check against encoded plan (only to confirm the run's inputs were these texts)
enc = json.loads((OUT / "encoded-plan.json").read_text())
for r in fit_rows + cal_rows:
    rid = f"{r['g']}:clear:o{r['o']}:h{r['h']}:i{r['i']}"
    ids = tok.encode(r["text"], add_special_tokens=False).ids
    assert ids == enc["layouts"][rid]["input_ids"], rid
    assert ids[-1] == waited_ids[0] and len(ids) == 19
    for s in (0, 1):
        bids = tok.encode(r["text"] + SUFFIX[s], add_special_tokens=False).ids
        assert bids == enc["layouts"][rid]["branches"][s]["input_ids"], (rid, s)
        for t, tid in ((" red", RED), (" blue", BLUE)):
            assert tok.encode(r["text"] + SUFFIX[s] + t, add_special_tokens=False).ids == bids + [tid]
assert enc["target_ids"] == [RED, BLUE]
print("own rendering+tokenization equals encoded plan for all 64 clear rows and 128 branches")

raw = [load_file(str(OUT / f"raw/{k:04d}.safetensors")) for k in range(128)]

# Own fit in FP64 from block-24 inputs of the 32 fit prefixes
F = torch.stack([raw[k]["h24"].double() for k in range(32)])
cls = np.array([r["cls"] == "FIRST" for r in fit_rows])
mu1 = F[torch.tensor(cls)].mean(0); mu2 = F[torch.tensor(~cls)].mean(0)
v = mu1 - mu2; m = (mu1 + mu2) / 2
fitted = load_file(str(OUT / "fitted.safetensors"))
print("refit equals retained fitted:", {k: bool(torch.equal(a, fitted[k])) for k, a in
      dict(mu_first=mu1, mu_second=mu2, v=v, m=m).items()},
      "max abs diff", max(float((a - fitted[k]).abs().max()) for k, a in dict(mu_first=mu1, mu_second=mu2, v=v, m=m).items()))
print("||v||/max||mu|| =", float(v.norm() / max(mu1.norm(), mu2.norm())))
vv = float(v @ v)
R = lambda h: float(2 * (h.double() - m) @ v / vv)
fitR = [R(raw[k]["h24"]) for k in range(32)]
print("fit in-sample R: FIRST", [round(x, 3) for x, c in zip(fitR, cls) if c], "\n SECOND", [round(x, 3) for x, c in zip(fitR, cls) if not c])

def lse(x):
    x = x.astype(np.float64); mx = x.max()
    return mx + math.log(math.fsum(np.exp(x - mx).tolist()))

results = []
for idx, r in enumerate(cal_rows):
    kp = 32 + idx
    kd = [64 + 2 * idx, 64 + 2 * idx + 1]
    hp = raw[kp]["h24"]
    for k in kd:  # boundary features must match prefix-only
        for f in ("h24", "h14_boundary_before", "h14_boundary_after", "edit_before", "edit_after", "h14_wrong_before"):
            assert torch.equal(raw[k][f], raw[kp][f]), (k, f)
    rv = R(hp)
    rcls = "FIRST" if rv >= .25 else "SECOND" if rv <= -.25 else "UNRESOLVED"
    br = []
    for s, k in enumerate(kd):
        lg = raw[k]["projected_logits"].float().numpy().astype(np.float64)  # bf16 -> f32 exact -> f64 exact
        Z = lse(lg)
        Zt = lse(lg[:tok.get_vocab_size(with_added_tokens=True)])
        lr, lb = lg[RED] - Z, lg[BLUE] - Z
        Lval = lr - lb
        M = math.exp(lr) + math.exp(lb)
        sign = 1 if r["expected"] == "red" else -1
        top = np.argsort(-lg)[:5]
        br.append(dict(s=s, L=Lval, M=M, margin=sign * Lval, logit_red=float(lg[RED]), logit_blue=float(lg[BLUE]),
                       Z=Z, Z_tokenizer_rows=Zt,
                       top=[(tok.id_to_token(int(t)), round(float(lg[t] - Z), 3)) for t in top]))
    joint = rcls == r["cls"] and all(b["M"] >= .05 and b["margin"] >= .30 for b in br)
    results.append(dict(r, R=rv, Rclass=rcls, br=br, joint=joint))

def cnt(pred):
    return sum(1 for x in results if pred(x))
tot = cnt(lambda x: x["joint"])
print("\nJOINT", tot, "/ 32")
for g in sorted({x["g"] for x in results}):
    print(" group", g, cnt(lambda x: x["g"] == g and x["joint"]), "/8")
for c in ("FIRST", "SECOND"):
    print(" class", c, cnt(lambda x: x["cls"] == c and x["joint"]), "/16")
for o, h in product((0, 1), repeat=2):
    print(f" cell o{o}:h{h}", cnt(lambda x: (x["o"], x["h"]) == (o, h) and x["joint"]), "/8")
print("readout class correct", cnt(lambda x: x["Rclass"] == x["cls"]), "/32; unresolved", cnt(lambda x: x["Rclass"] == "UNRESOLVED"))
print("R FIRST range", min(x["R"] for x in results if x["cls"] == "FIRST"), max(x["R"] for x in results if x["cls"] == "FIRST"))
print("R SECOND range", min(x["R"] for x in results if x["cls"] == "SECOND"), max(x["R"] for x in results if x["cls"] == "SECOND"))
allb = [(x, b) for x in results for b in x["br"]]
print("covered", sum(b["M"] >= .05 for _, b in allb), "/64; min M", min(b["M"] for _, b in allb))
print("L>0", sum(b["L"] > 0 for _, b in allb), "L==0", sum(b["L"] == 0 for _, b in allb), "L<0", sum(b["L"] < 0 for _, b in allb))
Ls = sorted(b["L"] for _, b in allb); print("median L", (Ls[31] + Ls[32]) / 2, "range", Ls[0], Ls[-1])
for e in ("red", "blue"):
    print(f" both margins>=.30 expected {e}:", cnt(lambda x: x["expected"] == e and all(b["margin"] >= .30 for b in x["br"])), "/16",
          "| both covered & margins & R:", cnt(lambda x: x["expected"] == e and x["joint"]), "/16")
print("max |Z - Z_tokenizer_rows|", max(abs(b["Z"] - b["Z_tokenizer_rows"]) for _, b in allb))

# compare to derived.json (only as a cross-check after own computation)
der = json.loads((OUT / "derived.json").read_text())
md = 0.0
for idx, x in enumerate(results):
    rid = f"{x['g']}:clear:o{x['o']}:h{x['h']}:i{x['i']}"
    d0 = der[f"{rid}:calibration_prefix:clean"]
    md = max(md, abs(d0["r"] - x["R"]))
    for b in x["br"]:
        d = der[f"{rid}:calibration_diagnostic:clean:s{b['s']}"]
        md = max(md, abs(d["L"] - b["L"]), abs(d["mass"] - b["M"]), abs(d["r"] - x["R"]))
print("max abs diff vs derived.json (r, L, mass):", md)

json.dump([{k: v for k, v in x.items()} for x in results],
          open(Path(sys.argv[1]) / "cal_results.json", "w"), indent=1, default=float)
