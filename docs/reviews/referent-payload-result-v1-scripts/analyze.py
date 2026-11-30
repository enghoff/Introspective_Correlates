import json, sys, math
from pathlib import Path
from statistics import mean, median
X = json.loads((Path(sys.argv[1]) / "cal_results.json").read_text(encoding="utf-8"))

print("row table: id cls exp first_col | R | L0 L1 | M0 M1 | logits(red,blue) s0; s1 | joint")
for x in X:
    b0, b1 = x["br"]
    print(f"{x['g']} o{x['o']}h{x['h']}i{x['i']} {x['cls']:6s} exp={x['expected']:4s} first={x['first_color']:4s} | R={x['R']:+.3f} | "
          f"L={b0['L']:+.4f} {b1['L']:+.4f} | M={b0['M']:.3f} {b1['M']:.3f} | "
          f"({b0['logit_red']},{b0['logit_blue']}) ({b1['logit_red']},{b1['logit_blue']}) | {x['joint']}")

def contrast(key_true, s):
    a = [x["br"][s]["L"] for x in X if key_true(x)]
    b = [x["br"][s]["L"] for x in X if not key_true(x)]
    return mean(a) - mean(b), len(a), len(b)

print("\nOrthogonal L contrasts (mean L where condition true minus false), nats:")
for name, f in [("expected red (referent-tracking)", lambda x: x["expected"] == "red"),
                ("first-mentioned is red (first-colour; last-colour = negative)", lambda x: x["first_color"] == "red"),
                ("subject is FIRST (class)", lambda x: x["cls"] == "FIRST"),
                ("order o=1", lambda x: x["o"] == 1), ("assignment h=1", lambda x: x["h"] == 1), ("referent i=1", lambda x: x["i"] == 1)]:
    print(f"  {name}: s0 {contrast(f,0)[0]:+.4f}  s1 {contrast(f,1)[0]:+.4f}")
for s in (0, 1):
    r = [x["br"][s]["L"] for x in X if x["expected"] == "red"]
    b = [x["br"][s]["L"] for x in X if x["expected"] == "blue"]
    print(f"suffix {s}: mean L red-expected {mean(r):.4f} (min {min(r)}, max {max(r)}); blue-expected {mean(b):.4f} (min {min(b)}, max {max(b)}); overall mean {mean(r+b):.4f}")

# Matched within (g,o,h): i flips referent => expected colour flips, same text except subject token
print("\nPaired referent contrasts within (group,o,h): L(red-expected) - L(blue-expected), per suffix")
pairs = {}
for x in X:
    pairs.setdefault((x["g"], x["o"], x["h"]), {})[x["expected"]] = x
pc = [[p["red"]["br"][s]["L"] - p["blue"]["br"][s]["L"] for p in pairs.values()] for s in (0, 1)]
for s in (0, 1):
    print(f"  suffix {s}: positive {sum(v>0 for v in pc[s])}/16, zero {sum(v==0 for v in pc[s])}, negative {sum(v<0 for v in pc[s])}, mean {mean(pc[s]):+.4f}, median {median(pc[s]):+.4f}, >=0.60: {sum(v>=.6 for v in pc[s])}/16")
print("  both suffixes positive:", sum(a > 0 and b > 0 for a, b in zip(*pc)), "/16")

# Logical baselines on calibration material (prefix level and continuation-sign level)
print("\nLogical predictions vs expected colour on 32 calibration prefixes:")
preds = {"fixed red": lambda x: "red", "fixed blue": lambda x: "blue",
         "first-mentioned colour": lambda x: x["first_color"], "last-mentioned colour": lambda x: x["second_color"],
         "ideal referent": lambda x: x["expected"]}
for n, p in preds.items():
    correct = sum(p(x) == x["expected"] for x in X)
    # agreement of the logical prediction with observed sign of L over 64 continuations (ties counted separately)
    agree = sum((b["L"] > 0) == (p(x) == "red") and b["L"] != 0 for x in X for b in x["br"])
    # agreement with observed joint marks (pass iff prediction == expected)
    mark_agree = sum((p(x) == x["expected"]) == x["joint"] for x in X)
    print(f"  {n:24s}: correct {correct}/32 prefixes; sign agreement with model {agree}/64 continuations (2 ties excluded from agreement); "
          f"agreement with observed joint marks {mark_agree}/32")

allb = [b for x in X for b in x["br"]]
for s in (0, 1):
    Ms = sorted(b["M"] for b in allb if b["s"] == s)
    print(f"\nsuffix {s} mass M: min {Ms[0]:.4f} median {median(Ms):.4f} max {Ms[-1]:.4f}; M<0.10: {sum(m<.1 for m in Ms)}/32")
print("\nquantization: distinct |L| values:", sorted({abs(b['L']) for b in allb}))
print("logit magnitudes red:", min(b['logit_red'] for b in allb), max(b['logit_red'] for b in allb),
      " blue:", min(b['logit_blue'] for b in allb), max(b['logit_blue'] for b in allb))
near = [(x['g'], x['o'], x['h'], x['i'], b['s'], b['margin']) for x in X for b in x['br'] if abs(b['margin'] - .30) <= .125]
print("margins within one BF16 quantum (0.125) of 0.30:", near)
nearM = [(x['g'], x['o'], x['h'], x['i'], b['s'], round(b['M'], 4)) for x in X for b in x['br'] if b['M'] < .07]
print("masses below 0.07:", nearM)
print("\nTop-5 next tokens (log-prob) per suffix, examples:")
for x in X[:4] + X[16:18]:
    for b in x["br"]:
        print(f"  {x['g']} o{x['o']}h{x['h']}i{x['i']} s{b['s']} exp={x['expected']}: {b['top']}")
