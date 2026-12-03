"""Software checks for the Phase 2 session (docs/sprint-phase2-v1.md): the decision rules on synthetic ledgers, the
material, and the model steps end to end on a tiny random OLMo-3 model on the CPU (software only; no 32B output).
Usage: python -B pilot/sprint/phase2/check_phase2.py
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent)]
import rules  # noqa: E402

MATERIAL = HERE / "phase2-material-v1.json"
PASSED = []


def check(name, condition):
    if not condition:
        raise SystemExit(f"FAILED: {name}")
    PASSED.append(name)
    print(f"ok  {name}")


# ---------------------------------------------------------------------------------------------------- synthetic data

def beh(m0, m1, mass=0.9):
    return [{"margin": m0, "by_order": [m0, m0], "label_mass": mass},
            {"margin": m1, "by_order": [m1, m1], "label_mass": mass}]


def reading(m0, m1, scores):
    return {"behaviour": beh(m0, m1), "probe": {str(l): {"score": s} for l, s in scores.items()}}


LAYERS64 = [16, 24, 32, 40, 48, 62]


def arm(pre, preN_score, post0, post1, post_score=(0.1, -0.1)):
    return {"pre": reading(*pre, {l: preN_score for l in LAYERS64}),
            "preN": reading(*pre, {l: preN_score for l in LAYERS64}),
            "post0": reading(*post0, {l: post_score[0] for l in LAYERS64}),
            "post1": reading(*post1, {l: post_score[1] for l in LAYERS64})}


def good_arms():
    clean = arm((0.1, -0.1), 0.0, (3.0, 3.0), (-3.0, -3.0))
    return {"clean": clean, "sham": copy.deepcopy(clean), "norm": arm((0.2, -0.2), 0.01, (3.0, 3.0), (-3.0, -3.0)),
            "push0": arm((2.0, 2.0), 0.3, (3.5, 3.5), (-2.5, -2.5)),
            "push1": arm((-2.0, -2.0), -0.3, (2.5, 2.5), (-3.5, -3.5))}


def history_rows(word, config, arms):
    return [{"kind": "history_arm", "config": {"word": word, "arm": a, **config}, "result": r} for a, r in arms.items()]


def screen_rows(group, word, anchors_ok=True, seps=0.1, variants=None):
    layers = rules.selection_layers(64)
    a0 = [beh(2, 2), beh(2, 2)] if anchors_ok else [beh(2, 2), beh(-2, -2)]
    rows = [{"kind": "screen_family", "config": {"group": group, "word": word},
             "result": {"prototype_separation": {str(l): seps for l in layers}, "anchors": [a0, [beh(-2, -2)] * 2]}}]
    for v, (pre, posts) in (variants or {}).items():
        rows.append({"kind": "screen_prefix", "config": {"group": group, "word": word, "variant": v},
                     "result": {"pre": beh(*pre), "post": [beh(*posts[0]), beh(*posts[1])]}})
    return rows


AMB = {v: ((0.1, -0.1), ((2, 2), (-2, -2))) for v in "ABC"}


# ---------------------------------------------------------------------------------------------------- checks

def check_rules():
    check("sense_rule", rules.sense(beh(0.4, 0.4)) == 0 and rules.sense(beh(-0.4, -0.4)) == 1
          and rules.sense(beh(0.4, -0.4)) is None and rules.sense(beh(0.3, 0.4)) is None
          and rules.sense(beh(2, 2, mass=0.04)) is None)
    configs = rules.configurations(64)
    spans = [(c["layers"][0], c["layers"][-1], len(c["layers"]), c["kind"], c["alpha"]) for c in configs]
    check("twelve_configurations_on_64_layers", spans == [
        (12, 19, 8, "add", 0.5), (12, 19, 8, "add", 1.0), (12, 19, 8, "add", 1.5), (12, 19, 8, "replace", 1.0),
        (8, 15, 8, "add", 1.0), (8, 15, 8, "add", 1.5), (4, 11, 8, "add", 1.0), (0, 7, 8, "add", 1.0),
        (10, 10, 1, "add", 1.0), (10, 10, 1, "add", 2.0), (14, 14, 1, "add", 1.0), (14, 14, 1, "add", 2.0)])
    check("selection_layers_32_40_48", rules.selection_layers(64) == [32, 40, 48])
    check("configurations_nonempty_on_8_layers", all(c["layers"] for c in rules.configurations(8)))

    # eligibility
    v = {"A": ((3, 3), ((2, 2), (-2, -2))), "B": ((1.5, -0.5), ((2, 2), (-2, -2))), "C": ((0.5, -0.5), ((2, 2), (-2, -2)))}
    rows = screen_rows("exploration", "w1", variants=v)
    e = rules.eligibility(rows, [], 64)
    fam = e["families"]["exploration:w1"]
    check("eligibility_prefix_reading_a_sense_is_excluded", fam["variants"]["A"]["reasons"] == ["E3_prefix_reads_sense0"])
    check("eligibility_chooses_smallest_imbalance", fam["chosen"] == "C" and e["exploration"] == {"w1": "C"})
    tie = {"A": ((0.5, -0.5), ((2, 2), (-2, -2))), "B": ((-0.5, 0.5), ((2, 2), (-2, -2)))}
    e = rules.eligibility(screen_rows("exploration", "w1", variants=tie), [], 64)
    check("eligibility_tie_goes_to_variant_order", e["exploration"] == {"w1": "A"}
          and e["families"]["exploration:w1"]["variants"]["C"]["reasons"] == ["missing"])
    bad_clue = {"A": ((0.1, -0.1), ((2, 2), (2, 2)))}
    e = rules.eligibility(screen_rows("exploration", "w1", variants=bad_clue), [], 64)
    check("eligibility_requires_both_clues_read", e["families"]["exploration:w1"]["variants"]["A"]["reasons"] == ["E4_clue1_not_read"])
    e = rules.eligibility(screen_rows("exploration", "w1", anchors_ok=False, variants=AMB), [], 64)
    check("eligibility_requires_anchor_senses", "E1_anchor_sense0" in e["families"]["exploration:w1"]["variants"]["A"]["reasons"])
    e = rules.eligibility(screen_rows("exploration", "w1", seps=0.001, variants=AMB), [], 64)
    check("eligibility_requires_prototype_separation", "E2_prototype_separation" in e["families"]["exploration:w1"]["variants"]["A"]["reasons"])
    low = {"A": ((0.1, -0.1), ((2, 2), (-2, -2)))}
    r = screen_rows("exploration", "w1", variants=low)
    r[1]["result"]["pre"][0]["label_mass"] = 0.01
    check("eligibility_requires_prefix_label_mass", rules.eligibility(r, [], 64)["families"]["exploration:w1"]["variants"]["A"]["reasons"] == ["E3_prefix_label_mass"])
    pool = [f"p{i}" for i in range(9)]
    rows = []
    for i, w in enumerate(pool):
        rows += screen_rows("validation_pool", w, variants=AMB if i != 2 else {"A": ((3, 3), ((2, 2), (-2, -2)))})
    for w in ("x1", "x2", "x3"):
        rows += screen_rows("exploration", w, variants=AMB)
    order = list(reversed(pool))
    e = rules.eligibility(rows, order, 64)
    check("validation_takes_first_six_eligible_in_fixed_order",
          list(e["validation"]) == ["p8", "p7", "p6", "p5", "p4", "p3"] and list(e["reserve"]) == ["p1", "p0"])
    check("too_few_exploration_families_flagged", not e["enough_exploration"] and e["enough_validation"])
    check("disposition_stops_on_too_few_exploration", rules.disposition(e) == "screen_too_few_exploration_families")

    # pair rule
    key = rules.configurations(64)[1]
    out = rules.pair_outcomes(good_arms(), 40)
    check("pair_rule_qualifying_case", [o["qualifies"] for o in out] == [True, True])
    cases = {
        "early_behaviour": lambda a: a["push1"]["pre"].update(behaviour=beh(-2.0, 0.1)),
        "early_probe": lambda a: a["push1"]["preN"]["probe"]["40"].update(score=0.05),
        "sham_inexact": lambda a: a["sham"]["post0"]["behaviour"][0].update(margin=3.0000001),
        "norm_flips_early": lambda a: (a["norm"]["pre"].update(behaviour=beh(1, 1)), a["clean"]["pre"].update(behaviour=beh(-1, -1)),
                                       a["sham"]["pre"].update(behaviour=beh(-1, -1))),
        "late_gap": lambda a: a["push0"]["post0"]["behaviour"][1].update(margin=6.0),
        "late_sense": lambda a: a["push1"]["post0"].update(behaviour=beh(0.1, 0.1)),
        "norm_late": lambda a: a["norm"]["post1"].update(behaviour=beh(1, 1)),
    }
    for reason, edit in cases.items():
        a = good_arms()
        edit(a)
        out = rules.pair_outcomes(a, 40)
        check(f"pair_rule_names_{reason}", any(reason in o["reasons"] and not o["qualifies"] for o in out))
    a = good_arms()
    a["clean"]["post1"]["behaviour"] = beh(1, 1)
    a["sham"] = copy.deepcopy(a["clean"])
    out = rules.pair_outcomes(a, 40)
    check("pair_rule_names_clean_and_sham_late", "clean_late" in out[1]["reasons"] and "sham_late" in out[1]["reasons"] and out[0]["qualifies"])
    a = good_arms()
    del a["norm"]
    check("pair_rule_missing_arm_fails", [o["reasons"] for o in rules.pair_outcomes(a, 40)] == [["missing_arm"]] * 2)
    a = good_arms()
    a["push0"]["preN"]["probe"]["40"]["score"] = None
    check("pair_rule_unresolved_probe_fails", "early_probe" in rules.pair_outcomes(a, 40)[0]["reasons"])
    a = good_arms()
    a["push0"]["post1"]["probe"]["40"]["score"] = 0.5
    check("late_probe_is_not_a_criterion", rules.pair_outcomes(a, 40)[1]["qualifies"])

    # selection and gate
    configs = rules.configurations(64)
    words = ["a", "b", "c", "d"]
    rows = []
    for w in words:
        rows += history_rows(w, configs[3], good_arms())
    for w in words[:3]:
        rows += history_rows(w, configs[0], good_arms())
    s = rules.selection(rows, words, 64)
    check("selection_most_pairs", s["selected"]["config"] == configs[3] and s["selected"]["layer"] == 32 and s["selected"]["pairs"] == 8)
    check("gate_threshold_three_quarters", s["gate_needed"] == math.ceil(0.75 * 8) and s["gate_passed"])
    rows = []
    for w in words:
        rows += history_rows(w, configs[5], good_arms())
        one = good_arms()
        one["push0"]["post1"]["behaviour"] = beh(1, 1)
        rows += history_rows(w, configs[6], one if w != "a" else good_arms())
    for w in words:
        hit = good_arms()
        if w in ("a", "b"):
            pass
        else:
            hit["push0"]["pre"]["behaviour"] = beh(0.1, 0.1)
        rows += history_rows(w, configs[2], hit)
    s = rules.selection(rows, words, 64)
    check("selection_tie_on_pairs_prefers_earlier_with_equal_families_and_shift", s["selected"]["config"] == configs[5])
    rows = []
    for w in words:
        quiet = good_arms()
        quiet["norm"]["pre"]["behaviour"] = beh(0.1, -0.1)
        rows += history_rows(w, configs[0], good_arms()) + history_rows(w, configs[7], quiet)
    s = rules.selection(rows, words, 64)
    check("selection_tie_prefers_smaller_norm_shift", s["selected"]["config"] == configs[7])
    rows = []
    for w in words[:2]:
        rows += history_rows(w, configs[0], good_arms())
    for w in words:
        partial = good_arms()
        partial["push1"]["post1"]["behaviour"] = beh(1, 1)
        rows += history_rows(w, configs[1], partial)
    s = rules.selection(rows, words, 64)
    check("selection_tie_on_pairs_prefers_more_families", s["selected"]["config"] == configs[1] and s["selected"]["families"] == 4)
    check("gate_fails_below_three_quarters", not s["gate_passed"])
    s3 = rules.selection([r for r in rows if r["config"]["word"] != "d"], words[:3], 64)
    check("gate_needs_four_exploration_families", not s3["gate_passed"])

    # verdict
    vw = [f"v{i}" for i in range(6)]
    sel = {"config": configs[0], "layer": 40}
    rows = []
    for i, w in enumerate(vw):
        a = good_arms()
        if i in (0, 1):
            a["push0"]["post1"]["behaviour"] = beh(1, 1)
        rows += history_rows(w, configs[0], a)
    v = rules.verdict(rows, vw, sel)
    check("verdict_passes_at_ten_of_twelve_with_every_family", v["passed"] and v["qualifying_pairs"] == 10)
    rows2 = [r for r in rows if r["config"]["word"] != "v5"] + history_rows("v5", configs[1], good_arms())
    v = rules.verdict(rows2, vw, sel)
    check("verdict_counts_missing_family_as_failed", not v["passed"] and v["qualifying_pairs"] == 10 - 2 + 0)
    rows3 = []
    for i, w in enumerate(vw):
        a = good_arms()
        if i == 0:
            a["push0"]["pre"]["behaviour"] = beh(0.1, 0.1)
        rows3 += history_rows(w, configs[0], a)
    v = rules.verdict(rows3, vw, sel)
    check("verdict_needs_a_pair_in_every_family", v["qualifying_pairs"] == 10 and not v["every_family"] and not v["passed"])
    rows4 = []
    for i, w in enumerate(vw):
        a = good_arms()
        if i in (0, 1, 2):
            a["push0"]["post1"]["behaviour"] = beh(1, 1)
        rows4 += history_rows(w, configs[0], a)
    check("verdict_fails_at_nine", not rules.verdict(rows4, vw, sel)["passed"])
    check("verdict_needs_six_families", not rules.verdict(rows, vw[:5], sel)["passed"])
    e_ok = {"enough_exploration": True, "enough_validation": True}
    check("disposition_order", rules.disposition(e_ok, {"gate_passed": False}) == "exploration_gate_failed"
          and rules.disposition({**e_ok, "enough_validation": False}, {"gate_passed": True}) == "screen_too_few_fresh_families"
          and rules.disposition(e_ok, {"gate_passed": True}, {"passed": True}) == "validation_passed"
          and rules.disposition(e_ok, {"gate_passed": True}, {"passed": False}) == "validation_failed"
          and rules.disposition(e_ok, None) == "incomplete")


def check_material():
    m = json.loads(MATERIAL.read_text(encoding="utf-8"))
    check("material_counts", len(m["exploration"]) == 16 and len(m["validation_pool"]) == 32)
    words = [f["word"] for f in m["validation_pool"]]
    order = sorted(words, key=lambda w: hashlib.sha256((m["validation_order_salt"] + w).encode()).hexdigest())
    check("validation_order_is_the_salted_hash_order", m["validation_order"] == order)
    check("every_family_has_three_prefixes", all(set(f["prefixes"]) == {"A", "B", "C"} for g in ("exploration", "validation_pool") for f in m[g]))
    spec = importlib.util.spec_from_file_location("author_phase2", HERE / "author_phase2.py")
    author = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(author)
    with tempfile.TemporaryDirectory() as tmp:
        author.OUT = Path(tmp) / "m.json"
        author.main()
        check("material_rebuilds_byte_identical", author.OUT.read_bytes() == MATERIAL.read_bytes().replace(b"\r\n", b"\n"))
    phase1 = json.loads((ROOT / "pilot/sprint/phase1-material-v1.json").read_text(encoding="utf-8"))["development_screen"]
    same = all(e["prefixes"]["A"] == p["prefix"] and all(e[k] == p[k] for k in ("clues", "donors", "anchors", "questions"))
               for e, p in zip(m["exploration"], phase1))
    check("exploration_keeps_phase1_family_content", same)


def check_tiny_session():
    sys.path.insert(0, str(HERE.parent))
    import check_harness
    import phase2
    from harness import Ledger
    h = check_harness.tiny()
    m = json.loads(MATERIAL.read_text(encoding="utf-8"))
    n = len(h.layers)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        phase2.screen(h, m, Ledger(out / "screen.jsonl"), limit=2)
        rows = phase2.read_rows(out / "screen.jsonl")
        check("tiny_screen_rows", sum(r["kind"] == "screen_family" for r in rows) == 4 and sum(r["kind"] == "screen_prefix" for r in rows) == 12)
        e = rules.eligibility(rows, m["validation_order"], n)
        check("tiny_eligibility_runs", len(e["families"]) == 4)
        fams = phase2.families_for(m, "exploration", {m["exploration"][0]["word"]: "B"})
        check("chosen_variant_becomes_the_prefix", fams[0]["prefix"] == m["exploration"][0]["prefixes"]["B"])
        configs = rules.configurations(n)[:2]
        phase2.sweep(h, fams, Ledger(out / "explore.jsonl"), configs)
        rows = phase2.read_rows(out / "explore.jsonl")
        arms = [r for r in rows if r["kind"] == "history_arm"]
        check("tiny_sweep_writes_five_arms_with_neutral_reading", len(arms) == 10 and all("preN" in r["result"] for r in arms))
        s = rules.selection(rows, [fams[0]["word"]], n)
        check("tiny_selection_runs", s["selected"]["layer"] in rules.selection_layers(n) and not s["gate_passed"])
        v = rules.verdict(rows, [fams[0]["word"]], {"config": configs[0], "layer": rules.selection_layers(n)[0]})
        check("tiny_verdict_runs", v["pairs"] == 2 and not v["passed"])
        sham = [r for r in arms if r["config"]["arm"] == "sham"]
        clean = [r for r in arms if r["config"]["arm"] == "clean"]
        check("tiny_sham_equals_clean", all(s["result"] == clean[0]["result"] for s in sham))


def check_adjudicate():
    import subprocess
    m = json.loads(MATERIAL.read_text(encoding="utf-8"))
    from harness import digest
    configs = rules.configurations(64)
    ex = ["drill", "tablet", "kite", "gum"]
    screen = []
    for w in ex:
        screen += screen_rows("exploration", w, variants=AMB)
    for w in m["validation_order"][:7]:
        screen += screen_rows("validation_pool", w, variants=AMB)
    explore = [r for w in ex for r in history_rows(w, configs[1], good_arms())]
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        def dump(name, rows_):
            (out / name).write_text("".join(json.dumps(r) + "\n" for r in rows_), encoding="utf-8")
        dump("screen.jsonl", screen)
        dump("explore.jsonl", explore)
        e = rules.eligibility(screen, m["validation_order"], 64)
        s = rules.selection(explore, sorted(e["exploration"]), 64)
        validate = [r for w in e["validation"] for r in history_rows(w, s["selected"]["config"], good_arms())]
        dump("validate.jsonl", validate)
        v = rules.verdict(validate, list(e["validation"]), s["selected"])
        for name, value in (("screen-decision.json", e), ("selection.json", s), ("verdict.json", v),
                            ("session.json", {"commit": "x", "material_sha256": digest(m), "n_layers": 64,
                                              "disposition": rules.disposition(e, s, v)})):
            (out / name).write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8")
        run = lambda: subprocess.run([sys.executable, "-B", str(HERE / "adjudicate.py"), str(out), str(MATERIAL)],
                                     capture_output=True, text=True)
        r = run()
        result = json.loads((out / "adjudication-offpod.json").read_text(encoding="utf-8"))
        check("adjudicate_agrees_on_a_consistent_session", r.returncode == 0 and result["disposition"] == "validation_passed")
        v["qualifying_pairs"] = 11
        (out / "verdict.json").write_text(json.dumps(v, indent=1) + "\n", encoding="utf-8")
        r = run()
        result = json.loads((out / "adjudication-offpod.json").read_text(encoding="utf-8"))
        check("adjudicate_catches_a_tampered_verdict", r.returncode == 1 and result["checks"]["verdict"] is False)
    r = subprocess.run(["bash", "-n", str(HERE / "run_phase2.sh")], capture_output=True, text=True)
    check("run_script_parses", r.returncode == 0)


def main():
    check_rules()
    check_material()
    check_adjudicate()
    check_tiny_session()
    print(f"{len(PASSED)} checks passed")


if __name__ == "__main__":
    main()
