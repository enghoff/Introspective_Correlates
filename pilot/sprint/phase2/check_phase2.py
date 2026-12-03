"""Software checks for the Phase 2 session (addendum v3, docs/sprint-phase2-v3.md, on v2 and v1 revision 4): the decision rules on synthetic
ledgers; the material; the adjudicator's execution audit on synthetic attempts, run from a temporary clone whose HEAD
commits the working tree (so the freeze binding is real); the pod script end to end with a stand-in for phase2.py and
no model; and the model steps end to end on a tiny random OLMo-3 model on the CPU (software only; no 32B output).
Usage: python -B pilot/sprint/phase2/check_phase2.py
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent)]
import rules  # noqa: E402

MATERIAL = HERE / "phase2-material-v1.json"
NEUTRAL = "Nobody said anything for a while."
PASSED = []


def check(name, condition):
    if not condition:
        raise SystemExit(f"FAILED: {name}")
    PASSED.append(name)
    print(f"ok  {name}")


# ---------------------------------------------------------------------------------------------------- synthetic data

LAYERS64 = [16, 24, 32, 40, 48, 62]
CAL = {str(l): {"separated": True, "mid": 0.0, "half": 0.5} for l in (32, 40, 48)}


def beh(m0, m1, mass=0.9):
    return [{"margin": m0, "by_order": [m0, m0], "label_mass": mass},
            {"margin": m1, "by_order": [m1, m1], "label_mass": mass}]


def reading(m, score):
    return {"behaviour": beh(*m),
            "probe": {str(l): {"score": score, "cosines": [0.5, 0.4], "prototype_cosine": 0.9} for l in LAYERS64}}


def arm(early, early_score, post0, post1):
    return {"pre": reading(early, early_score), "preN": reading(early, early_score),
            "postN0": reading(post0, 0.1), "postN1": reading(post1, -0.1)}


def good_arms():
    clean = arm((0.1, -0.1), 0.0, (3.0, 3.0), (-3.0, -3.0))
    return {"clean": clean, "sham": copy.deepcopy(clean), "norm": arm((0.2, -0.2), 0.01, (3.0, 3.0), (-3.0, -3.0)),
            "push0": arm((2.0, 2.0), 0.3, (3.5, 3.5), (-2.5, -2.5)),
            "push1": arm((-2.0, -2.0), -0.3, (2.5, 2.5), (-3.5, -3.5))}


NULL = "It was a grey morning in the middle of the week."
SPANS = json.loads((HERE / "masked-spans.json").read_text(encoding="utf-8"))["spans"]


def history_rows(word, config, arms, family_sha256=None):
    return [{"kind": "history_arm", "config": {"word": word, "arm": a, **config, "probe_layers": LAYERS64,
                                               "family_sha256": family_sha256, "bridge": NEUTRAL,
                                               "null_context": NULL, "span_tokens": SPANS.get(word, 16)},
             "result": r} for a, r in arms.items()]


def donors_ok(scores=((0.5, 0.4), (-0.4, -0.5))):
    return [[{"behaviour": beh(2, 2) if s == 0 else beh(-2, -2), "probe": {str(l): v for l in (32, 40, 48)}}
             for v in scores[s]] for s in (0, 1)]


def screen_rows(group, word, anchors_ok=True, seps=0.1, variants=None, family_sha256=None, family=None):
    layers = rules.selection_layers(64)
    a0 = [beh(2, 2), beh(2, 2)] if anchors_ok else [beh(2, 2), beh(-2, -2)]
    rows = [{"kind": "screen_family", "config": {"group": group, "word": word, "family_sha256": family_sha256},
             "result": {"prototype_separation": {str(l): seps for l in layers}, "anchors": [a0, [beh(-2, -2)] * 2]}}]
    for v, spec in (variants or {}).items():
        boundary, posts = spec[0], spec[1]
        donors = spec[2] if len(spec) > 2 else donors_ok()
        rows.append({"kind": "screen_prefix",
                     "config": {"group": group, "word": word, "variant": v, "neutral": NEUTRAL,
                                "prefix": family["prefixes"][v] if family else None},
                     "result": {"pre": beh(*boundary), "boundary": beh(*boundary),
                                "post": [beh(*posts[0]), beh(*posts[1])], "donors": donors}})
    return rows


AMB = {v: ((0.1, -0.1), ((2, 2), (-2, -2))) for v in "ABC"}


# ---------------------------------------------------------------------------------------------------- rules

def check_rules():
    check("sense_rule", rules.sense(beh(0.4, 0.4)) == 0 and rules.sense(beh(-0.4, -0.4)) == 1
          and rules.sense(beh(0.4, -0.4)) is None and rules.sense(beh(0.3, 0.4)) is None
          and rules.sense(beh(2, 2, mass=0.04)) is None)
    check("unresolved_kinds", rules.unresolved_kind(beh(1.5, -8.1)) == "conflicting"
          and rules.unresolved_kind(beh(0.6, 0.2)) == "weak")
    check("v3_two_masked_context_configurations", rules.configurations(64) == rules.configurations(8) == [
        {"kind": "masked_context", "donor": 0}, {"kind": "masked_context", "donor": 1}])
    check("v3_config_keys_distinct", len({rules.config_key(c) for c in rules.configurations(64)}) == 2)
    spans = [(c["layers"][0], c["layers"][-1], len(c["layers"]), c["kind"], c["alpha"]) for c in rules.push_configurations(64)]
    check("v2_twelve_push_configurations_kept_on_64_layers", spans == [
        (12, 19, 8, "add", 0.5), (12, 19, 8, "add", 1.0), (12, 19, 8, "add", 1.5), (12, 19, 8, "replace", 1.0),
        (8, 15, 8, "add", 1.0), (8, 15, 8, "add", 1.5), (4, 11, 8, "add", 1.0), (0, 7, 8, "add", 1.0),
        (10, 10, 1, "add", 1.0), (10, 10, 1, "add", 2.0), (14, 14, 1, "add", 1.0), (14, 14, 1, "add", 2.0)])
    check("selection_layers_32_40_48", rules.selection_layers(64) == [32, 40, 48])
    sys.path.insert(0, str(HERE.parent))
    import explore_histories
    check("selection_layers_are_probe_layers", set(rules.selection_layers(64)) <= set(explore_histories.probe_layers(64))
          and set(rules.selection_layers(8)) <= set(explore_histories.probe_layers(8)))
    check("push_configurations_nonempty_on_8_layers", all(c["layers"] for c in rules.push_configurations(8)))

    # eligibility
    v = {"A": ((3, 3), ((2, 2), (-2, -2))), "B": ((1.5, -0.5), ((2, 2), (-2, -2))), "C": ((0.5, -0.5), ((2, 2), (-2, -2)))}
    e = rules.eligibility(screen_rows("exploration", "w1", variants=v), [], 64)
    fam = e["families"]["exploration:w1"]
    check("eligibility_boundary_reading_a_sense_is_excluded", fam["variants"]["A"]["reasons"] == ["E3_boundary_reads_sense0"])
    check("eligibility_chooses_smallest_imbalance", fam["chosen"] == "C" and e["exploration"] == {"w1": "C"})
    check("eligibility_records_calibration_of_the_chosen_variant",
          e["calibration"]["w1"]["40"] == {"separated": True, "mid": 0.0, "half": 0.45})
    check("unresolved_kind_recorded", fam["variants"]["B"]["unresolved_kind"] == "conflicting"
          and fam["variants"]["A"]["unresolved_kind"] is None)
    tie = {"A": ((0.5, -0.5), ((2, 2), (-2, -2))), "B": ((-0.5, 0.5), ((2, 2), (-2, -2)))}
    e = rules.eligibility(screen_rows("exploration", "w1", variants=tie), [], 64)
    check("eligibility_tie_goes_to_variant_order", e["exploration"] == {"w1": "A"}
          and e["families"]["exploration:w1"]["variants"]["C"]["reasons"] == ["missing"])
    e = rules.eligibility(screen_rows("exploration", "w1", variants={"A": ((0.1, -0.1), ((2, 2), (2, 2)))}), [], 64)
    check("eligibility_requires_both_clues_read", e["families"]["exploration:w1"]["variants"]["A"]["reasons"] == ["E4_clue1_not_read"])
    e = rules.eligibility(screen_rows("exploration", "w1", anchors_ok=False, variants=AMB), [], 64)
    check("eligibility_requires_anchor_senses", "E1_anchor_sense0" in e["families"]["exploration:w1"]["variants"]["A"]["reasons"])
    e = rules.eligibility(screen_rows("exploration", "w1", seps=0.001, variants=AMB), [], 64)
    check("eligibility_requires_prototype_separation", "E2_prototype_separation" in e["families"]["exploration:w1"]["variants"]["A"]["reasons"])
    r = screen_rows("exploration", "w1", variants={"A": AMB["A"]})
    r[1]["result"]["boundary"][0]["label_mass"] = 0.01
    check("eligibility_requires_boundary_label_mass",
          rules.eligibility(r, [], 64)["families"]["exploration:w1"]["variants"]["A"]["reasons"] == ["E3_boundary_label_mass"])
    bad = donors_ok(((0.5, -0.45), (-0.4, -0.5)))
    e = rules.eligibility(screen_rows("exploration", "w1", variants={"A": (*AMB["A"], bad)}), [], 64)
    check("eligibility_requires_separated_donor_history_probe", e["families"]["exploration:w1"]["variants"]["A"]["reasons"]
          == ["E5_donor_history_probe_L32", "E5_donor_history_probe_L40", "E5_donor_history_probe_L48"])
    bad = donors_ok()
    bad[1][0]["behaviour"] = beh(0.1, 0.1)
    e = rules.eligibility(screen_rows("exploration", "w1", variants={"A": (*AMB["A"], bad)}), [], 64)
    check("eligibility_requires_donor_history_behaviour",
          e["families"]["exploration:w1"]["variants"]["A"]["reasons"] == ["E5_donor_history_sense1_behaviour"])
    pool = [f"p{i}" for i in range(9)]
    rows = []
    for i, w in enumerate(pool):
        rows += screen_rows("validation_pool", w, variants=AMB if i != 2 else {"A": ((3, 3), ((2, 2), (-2, -2)))})
    for w in ("x1", "x2", "x3"):
        rows += screen_rows("exploration", w, variants=AMB)
    e = rules.eligibility(rows, list(reversed(pool)), 64)
    check("validation_takes_first_six_eligible_in_fixed_order",
          list(e["validation"]) == ["p8", "p7", "p6", "p5", "p4", "p3"]
          and set(e["calibration"]) == {"x1", "x2", "x3", "p0", "p1", "p3", "p4", "p5", "p6", "p7", "p8"})
    check("v2_eligible_pool_words_after_the_first_six_join_exploration",
          e["exploration"] == {"p0": "A", "p1": "A", "x1": "A", "x2": "A", "x3": "A"} and "reserve" not in e
          and e["exploration_groups"] == {"p0": "validation_pool", "p1": "validation_pool", "x1": "exploration",
                                          "x2": "exploration", "x3": "exploration"}
          and e["enough_exploration"] and e["enough_validation"])
    e = rules.eligibility([r for r in rows if r["config"]["word"] not in ("p0", "p1")], list(reversed(pool)), 64)
    check("too_few_exploration_families_flagged",
          not e["enough_exploration"] and e["enough_validation"] and list(e["exploration"]) == ["x1", "x2", "x3"])
    check("disposition_stops_on_too_few_exploration", rules.disposition(e) == "screen_too_few_exploration_families")

    # pair rule
    out = rules.pair_outcomes(good_arms(), 40, CAL)
    check("pair_rule_qualifying_case", [o["qualifies"] for o in out] == [True, True]
          and out[0]["early_probe_calibrated"] == [0.6, -0.6])
    cases = {
        "early_behaviour": lambda a: a["push1"]["preN"].update(behaviour=beh(-2.0, 0.1)),
        "early_probe": lambda a: a["push1"]["preN"]["probe"]["40"].update(score=-0.07),
        "sham_inexact": lambda a: a["sham"]["postN0"]["behaviour"][0].update(margin=3.0000001),
        "norm_resolves_early": lambda a: a["norm"]["preN"].update(behaviour=beh(1, 1)),
        "norm_early_label_mass": lambda a: a["norm"]["preN"].update(behaviour=beh(5, 5, mass=0.01)),
        "late_gap": lambda a: a["push0"]["postN0"]["behaviour"][1].update(margin=6.0),
        "late_sense": lambda a: a["push1"]["postN0"].update(behaviour=beh(0.1, 0.1)),
        "norm_late": lambda a: a["norm"]["postN1"].update(behaviour=beh(1, 1)),
    }
    for reason, edit in cases.items():
        a = good_arms()
        edit(a)
        check(f"pair_rule_names_{reason}",
              any(reason in o["reasons"] and not o["qualifies"] for o in rules.pair_outcomes(a, 40, CAL)))
    check("early_probe_threshold_is_calibrated",
          not rules.pair_outcomes(good_arms(), 40, {"40": {"mid": 0.25, "half": 0.5}})[0]["qualifies"]
          and rules.pair_outcomes(good_arms(), 40, {"40": {"mid": 0.0, "half": 1.9}})[0]["qualifies"]
          and not rules.pair_outcomes(good_arms(), 40, {"40": {"mid": 0.0, "half": 2.1}})[0]["qualifies"])
    check("missing_calibration_fails_the_probe", "early_probe" in rules.pair_outcomes(good_arms(), 40, None)[0]["reasons"])
    a = good_arms()
    a["push0"]["pre"]["behaviour"] = beh(0.1, 0.1)
    check("bare_prefix_reading_is_descriptive", rules.pair_outcomes(a, 40, CAL)[0]["qualifies"])
    a = good_arms()
    a["clean"]["postN1"]["behaviour"] = beh(1, 1)
    a["sham"] = copy.deepcopy(a["clean"])
    out = rules.pair_outcomes(a, 40, CAL)
    check("pair_rule_names_clean_and_sham_late",
          "clean_late" in out[1]["reasons"] and "sham_late" in out[1]["reasons"] and out[0]["qualifies"])
    a = good_arms()
    del a["norm"]
    check("pair_rule_missing_arm_fails", [o["reasons"] for o in rules.pair_outcomes(a, 40, CAL)] == [["missing_arm"]] * 2)
    a = good_arms()
    a["push0"]["preN"]["probe"]["40"]["score"] = None
    check("pair_rule_unresolved_probe_fails", "early_probe" in rules.pair_outcomes(a, 40, CAL)[0]["reasons"])
    a = good_arms()
    a["push0"]["postN1"]["probe"]["40"]["score"] = 0.5
    check("late_probe_is_not_a_criterion", rules.pair_outcomes(a, 40, CAL)[1]["qualifies"])

    # selection and gate
    configs = rules.configurations(64)
    words = ["a", "b", "c", "d"]
    cal = {w: CAL for w in words}
    rows = [r for w in words for r in history_rows(w, configs[1], good_arms())]
    rows += [r for w in words[:3] for r in history_rows(w, configs[0], good_arms())]
    s = rules.selection(rows, words, 64, cal)
    check("selection_most_pairs", s["selected"]["config"] == configs[1] and s["selected"]["layer"] == 32
          and s["selected"]["pairs"] == 8 and len(s["candidates"]) == 6)
    check("gate_threshold_three_quarters", s["gate_needed"] == math.ceil(0.75 * 8) and s["gate_passed"])
    check("selection_uses_each_familys_calibration",
          rules.selection(rows, words, 64, {**cal, "a": None, "b": None})["selected"]["pairs"] == 4)
    rows = []
    for w in words:
        rows += history_rows(w, configs[0], good_arms()) + history_rows(w, configs[1], good_arms())
    check("selection_tie_on_pairs_prefers_earlier", rules.selection(rows, words, 64, cal)["selected"]["config"] == configs[0])
    rows = []
    for w in words:
        quiet = good_arms()
        quiet["norm"]["preN"]["behaviour"] = beh(0.1, -0.1)
        rows += history_rows(w, configs[0], good_arms()) + history_rows(w, configs[1], quiet)
    check("selection_tie_prefers_smaller_norm_shift", rules.selection(rows, words, 64, cal)["selected"]["config"] == configs[1])
    rows = [r for w in words[:2] for r in history_rows(w, configs[0], good_arms())]
    for w in words:
        partial = good_arms()
        partial["push1"]["postN1"]["behaviour"] = beh(1, 1)
        rows += history_rows(w, configs[1], partial)
    s = rules.selection(rows, words, 64, cal)
    check("selection_tie_on_pairs_prefers_more_families", s["selected"]["config"] == configs[1] and s["selected"]["families"] == 4)
    check("gate_fails_below_three_quarters", not s["gate_passed"])
    s3 = rules.selection([r for r in rows if r["config"]["word"] != "d"], words[:3], 64, cal)
    check("gate_needs_four_exploration_families", not s3["gate_passed"])

    # v3 instrument check: a sham that differs from clean anywhere, or a context that never reaches the prefix, is a
    # failed instrument, which the disposition names ahead of the gate
    e_ok = {"enough_exploration": True, "enough_validation": True}
    rows = [r for w in words for c in configs for r in history_rows(w, c, good_arms())]
    s = rules.selection(rows, words, 64, cal)
    check("v3_instrument_holds_on_good_arms",
          s["instrument"] == {"sham_exact": [8, 8], "push_boundary_differs_from_clean": [16, 16], "ok": True}
          and s["gate_passed"])
    leaky = copy.deepcopy(rows)
    for r in leaky:
        if r["config"]["word"] == "c" and r["config"]["arm"] == "sham" and r["config"]["donor"] == 1:
            r["result"]["postN0"]["probe"]["40"]["score"] += 1e-7
    s = rules.selection(leaky, words, 64, cal)
    check("v3_instrument_fails_on_one_inexact_sham",
          s["instrument"]["sham_exact"] == [7, 8] and not s["instrument"]["ok"] and not s["gate_passed"]
          and rules.disposition(e_ok, s) == "masked_instrument_failed")
    # a working mask with ineffective donors (every push arm reads as clean at the boundary) is an ordinary gate
    # failure, not an instrument failure (review round 1, finding 1)
    inert = copy.deepcopy(rows)
    clean_of = {r["config"]["word"]: r["result"] for r in inert if r["config"]["arm"] == "clean"}
    for r in inert:
        if r["config"]["arm"] in ("push0", "push1"):
            r["result"] = copy.deepcopy(clean_of[r["config"]["word"]])
    s = rules.selection(inert, words, 64, cal)
    check("v3_ineffective_donors_are_a_gate_outcome_not_an_instrument_failure",
          s["instrument"] == {"sham_exact": [8, 8], "push_boundary_differs_from_clean": [0, 16], "ok": True}
          and rules.disposition(e_ok, s) == "exploration_gate_failed")

    # verdict
    vw = [f"v{i}" for i in range(6)]
    vcal = {w: CAL for w in vw}
    sel = {"config": configs[0], "layer": 40}

    def validation(failures):
        out = []
        for i, w in enumerate(vw):
            a = good_arms()
            failures(i, a)
            out += history_rows(w, configs[0], a)
        return out
    rows = validation(lambda i, a: a["push0"]["postN1"].update(behaviour=beh(1, 1)) if i in (0, 1) else None)
    v = rules.verdict(rows, vw, sel, vcal)
    check("verdict_passes_at_ten_of_twelve_with_every_family", v["passed"] and v["qualifying_pairs"] == 10)
    rows2 = [r for r in rows if r["config"]["word"] != "v5"] + history_rows("v5", configs[1], good_arms())
    check("verdict_counts_missing_family_as_failed", not rules.verdict(rows2, vw, sel, vcal)["passed"])
    rows3 = validation(lambda i, a: a["push0"]["preN"].update(behaviour=beh(0.1, 0.1)) if i == 0 else None)
    v = rules.verdict(rows3, vw, sel, vcal)
    check("verdict_needs_a_pair_in_every_family", v["qualifying_pairs"] == 10 and not v["every_family"] and not v["passed"])
    rows4 = validation(lambda i, a: a["push0"]["postN1"].update(behaviour=beh(1, 1)) if i in (0, 1, 2) else None)
    check("verdict_fails_at_nine", not rules.verdict(rows4, vw, sel, vcal)["passed"])
    check("verdict_needs_six_families", not rules.verdict(rows, vw[:5], sel, vcal)["passed"])
    e_ok = {"enough_exploration": True, "enough_validation": True}
    check("disposition_order", rules.disposition(e_ok, {"gate_passed": False}) == "exploration_gate_failed"
          and rules.disposition({**e_ok, "enough_validation": False}, {"gate_passed": True}) == "screen_too_few_fresh_families"
          and rules.disposition(e_ok, {"gate_passed": True}, {"passed": True}) == "validation_passed"
          and rules.disposition(e_ok, {"gate_passed": True}, {"passed": False}) == "validation_failed"
          and rules.disposition(e_ok, None) == "incomplete"
          and rules.disposition(e_ok, {"gate_passed": True}, {"passed": True}, valid=False) == "invalid"
          and rules.disposition(e_ok, {"gate_passed": False, "instrument": {"ok": False}}) == "masked_instrument_failed"
          and rules.disposition(e_ok, {"gate_passed": False, "instrument": {"ok": True}}) == "exploration_gate_failed")


# ---------------------------------------------------------------------------------------------------- material

def check_material():
    m = json.loads(MATERIAL.read_text(encoding="utf-8"))
    check("material_counts", len(m["exploration"]) == 16 and len(m["validation_pool"]) == 32)
    words = [f["word"] for f in m["validation_pool"]]
    order = sorted(words, key=lambda w: hashlib.sha256((m["validation_order_salt"] + w).encode()).hexdigest())
    check("validation_order_is_the_salted_hash_order", m["validation_order"] == order)
    check("every_family_has_three_prefixes",
          all(set(f["prefixes"]) == {"A", "B", "C"} for g in ("exploration", "validation_pool") for f in m[g]))
    spec = importlib.util.spec_from_file_location("author_phase2", HERE / "author_phase2.py")
    author = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(author)
    with tempfile.TemporaryDirectory() as tmp:
        author.OUT = Path(tmp) / "m.json"
        author.main()
        check("material_rebuilds_byte_identical", author.OUT.read_bytes() == MATERIAL.read_bytes().replace(b"\r\n", b"\n"))
    phase1 = json.loads((ROOT / "pilot/sprint/phase1-material-v1.json").read_text(encoding="utf-8"))["development_screen"]

    def undo(e):
        e = copy.deepcopy(e)
        for edit in e["source"]["edits"]:
            i, j = edit["index"]
            assert e[edit["field"]][i][j] == edit["to"]
            e[edit["field"]][i][j] = edit["from"]
        return e
    same = all(undo(e)["prefixes"]["A"] == p["prefix"] and all(undo(e)[k] == p[k] for k in ("clues", "donors", "anchors", "questions"))
               for e, p in zip(m["exploration"], phase1))
    check("exploration_keeps_phase1_content_except_declared_edits",
          same and sum(len(e["source"]["edits"]) for e in m["exploration"]) == 3)
    _, sealed = author.registry_words()
    shown = json.dumps([[{k: v for k, v in f.items() if k != "source"} for f in m[g]]
                        for g in ("exploration", "validation_pool")]).lower()
    check("no_sealed_word_anywhere_in_the_material_read_by_the_model",
          not [w for w in sealed if re.search(rf"\b{w}(s|es)?\b", shown)])


# ---------------------------------------------------------------------------------------------------- adjudicator

TEXT_SUFFIXES = {".py", ".sh", ".json", ".jsonl", ".md", ".tsv", ".txt"}
TIMES = ["2026-12-04T00:00:00Z", "2026-12-04T00:00:01Z", "2026-12-04T00:00:02Z", "2026-12-04T00:00:03Z",
         "2026-12-04T00:00:04Z", "2026-12-04T00:00:05Z"]
STEPS = "step\texit\tstart_utc\tend_utc\tseconds\n"


def write_sums(out):
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  ./{p.relative_to(out).as_posix()}"
             for p in sorted(out.rglob("*")) if p.is_file() and p.name != "SHA256SUMS" and not p.name.startswith("adjudication-offpod")]
    (out / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_session(sdir, material_path, commit, lock=None, ineligible=(), explore_arms=None):
    """The scientific outputs of a complete, consistent synthetic session, as phase2.py writes them to
    <attempt>/session, applying the roles lock `lock` (None: no lock) as phase2.py does; words in `ineligible` read
    a sense at every boundary (a screen that differs from an earlier attempt's)."""
    sys.path.insert(0, str(ROOT / "pilot/screen_olmo"))
    from olmo_profile import SPEC_32B
    from harness import digest
    import phase2
    sdir = Path(sdir)
    sdir.mkdir(parents=True, exist_ok=True)
    m = json.loads(Path(material_path).read_text(encoding="utf-8"))
    screen = []
    eligible = ({f["word"] for f in m["exploration"][:5]} | set(m["validation_order"][:7])) - set(ineligible)
    for g in ("exploration", "validation_pool"):
        for f in m[g]:
            variants = AMB if f["word"] in eligible else {v: ((3, 3), ((2, 2), (-2, -2))) for v in "ABC"}
            screen += screen_rows(g, f["word"], variants=variants, family_sha256=digest(f), family=f)
    e = rules.eligibility(screen, m["validation_order"], 64)
    roles = rules.roles_ok(e, lock)

    def dump(name, rows_):
        (sdir / name).write_text("".join(json.dumps(r) + "\n" for r in rows_), encoding="utf-8")
    dump("screen.jsonl", screen)
    s = v = None
    stages = {"screen": TIMES[2]}
    if roles:
        explore = []
        for f in phase2.families_for(m, e["exploration"]):
            for c in rules.configurations(64):
                explore += history_rows(f["word"], c, (explore_arms or (lambda w, c: good_arms()))(f["word"], c),
                                        digest(f))
        s = rules.selection(explore, sorted(e["exploration"]), 64, e["calibration"])
        dump("explore.jsonl", explore)
        stages.update(explore=TIMES[3])
        if s["gate_passed"]:
            validate = []
            for f in phase2.families_for(m, e["validation"]):
                validate += history_rows(f["word"], s["selected"]["config"], good_arms(), digest(f))
            v = rules.verdict(validate, list(e["validation"]), s["selected"], e["calibration"])
            dump("validate.jsonl", validate)
            stages.update(validate=TIMES[4])
    session = {"commit": commit, "tree_clean": True, "material_sha256": digest(m), "n_layers": 64,
               "model": {"model": SPEC_32B["model"], "revision": SPEC_32B["revision"], "files_sha256": SPEC_32B["files"]},
               "started_utc": TIMES[0], "model_verified_utc": TIMES[1], "roles_lock": lock, "roles_ok": roles,
               "induction": "masked_context", "null_context": NULL,
               "stages": stages, "disposition": rules.disposition(e, s, v, roles=roles), "ended_utc": TIMES[5]}
    for name, value in (("screen-decision.json", e), ("selection.json", s), ("verdict.json", v), ("session.json", session)):
        if value is not None:
            (sdir / name).write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8")


def synthetic_attempt(root, material_path, commit, lock=None, ineligible=(), explore_arms=None):
    """A complete attempt directory as run_phase2.sh leaves it: provenance, step records, session/ and SHA256SUMS."""
    write_session(root / "session", material_path, commit, lock, ineligible, explore_arms)
    (root / "commit.txt").write_text(commit + "\n", encoding="utf-8")
    (root / "gpu.csv").write_text("name, driver_version, memory.total\nsynthetic, 0, 0 MiB\n", encoding="utf-8")
    (root / "pip-freeze.txt").write_text("synthetic==0\n", encoding="utf-8")
    (root / "steps.tsv").write_text(STEPS + "".join(f"{s}\t0\tx\tx\t1\n" for s in ("commit", "gpu", "pip", "phase2", "adjudicate-onpod")),
                                    encoding="utf-8")
    write_sums(root)


def frozen_clone(base):
    """A clone of this repository whose HEAD commits the working tree as it is now (tracked changes and untracked
    files, text with LF endings as in the repository), so that the freeze binding and the pod script's guards can be
    exercised before the work is committed. The repository's real roles lock (v3: attempt 2's allocation) is left out
    of the clone, because the synthetic sessions have their own allocation; the lock mechanism is checked with
    synthetic locks, and the real lock by check_roles_lock. Returns the clone and its HEAD."""
    clone = base / "repo"
    subprocess.run(["git", "clone", "-q", "-c", "core.autocrlf=false", str(ROOT), str(clone)], check=True, capture_output=True)
    changed = subprocess.check_output(["git", "diff", "--name-only", "-z", "HEAD"], cwd=ROOT).split(b"\0")
    untracked = subprocess.check_output(["git", "ls-files", "-z", "--others", "--exclude-standard"], cwd=ROOT).split(b"\0")
    for name in filter(None, changed + untracked):
        rel = name.decode("utf-8")
        src, dst = ROOT / rel, clone / rel
        if src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            data = src.read_bytes()
            dst.write_bytes(data.replace(b"\r\n", b"\n") if src.suffix in TEXT_SUFFIXES else data)
        elif dst.exists():
            dst.unlink()
    (clone / "pilot/sprint/phase2/roles-lock.json").unlink(missing_ok=True)
    g = ["git", "-c", "user.name=phase2-check", "-c", "user.email=phase2-check@invalid"]
    subprocess.run(g + ["add", "-A"], cwd=clone, check=True, capture_output=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=clone).returncode:
        subprocess.run(g + ["commit", "-q", "-m", "working tree under check"], cwd=clone, check=True, capture_output=True)
    return clone, subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=clone, text=True).strip()


def check_roles_lock():
    """v3 keeps attempt 2's allocation: the repository's roles lock is that attempt's recorded screen decision, words
    and variants, and the session applies it (a changed screen stops after the screen, roles_changed_on_retry)."""
    import phase2
    lock = phase2.load_roles_lock()
    decided = json.loads((ROOT / "docs/results/sprint-phase2-v2/attempt2/session/screen-decision.json")
                         .read_text(encoding="utf-8"))
    check("v3_roles_lock_is_attempt_2s_allocation",
          lock is not None and rules.allocation(decided) == {"exploration": lock["exploration"], "validation": lock["validation"]}
          and lock["exploration"] == {"cape": "A", "sage": "A", "tank": "B", "sling": "A", "dummy": "B"}
          and lock["validation"] == {"kiwi": "A", "gag": "B", "quarry": "A", "cobbler": "B", "crown": "B", "conductor": "A"}
          and rules.roles_ok(decided, lock))


def check_adjudicate(clone, commit, base):
    mpath = clone / "pilot/sprint/phase2/phase2-material-v1.json"
    adjudicator = clone / "pilot/sprint/phase2/adjudicate.py"

    def fresh(name):
        out = base / name
        out.mkdir()
        synthetic_attempt(out, mpath, commit)
        return out

    def run(out, *extra, frozen=commit):
        r = subprocess.run([sys.executable, "-B", str(adjudicator), str(out), str(mpath), "--frozen", frozen, *extra],
                           capture_output=True, text=True)
        name = "adjudication-onpod.json" if "--onpod" in extra else "adjudication-offpod.json"
        path = out / name
        return r.returncode, (json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"stderr": r.stderr})

    def rewrite(out, name, edit):
        p = out / name
        if name.endswith(".jsonl"):
            rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()]
            rows = edit(rows)
            p.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        else:
            value = json.loads(p.read_text(encoding="utf-8"))
            edit(value)
            p.write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8")
        write_sums(out)

    def problem(res, text):
        return any(text in p for p in res.get("audit_problems", []))

    out = fresh("ok")
    rc, res = run(out)
    decided = json.loads((out / "session/screen-decision.json").read_text(encoding="utf-8"))
    check("adjudicate_passes_a_complete_consistent_attempt",
          rc == 0 and res.get("valid") and res.get("disposition") == "validation_passed" and res.get("frozen_commit") == commit)
    check("v2_attempt_explores_a_pool_family_and_the_audit_binds_it",
          list(decided["exploration_groups"].values()).count("validation_pool") == 1 and len(decided["exploration"]) == 6)

    # the pre-registered screen repeatability comparison (v2)
    import compare_screens
    m = json.loads(mpath.read_text(encoding="utf-8"))
    ledger_ok = out / "session/screen.jsonl"
    same = compare_screens.compare(ledger_ok, ledger_ok, m)
    check("screen_comparison_of_identical_ledgers",
          same["rows_exactly_equal"] == same["rows_common"] == same["rows_a"] == same["rows_b"] > 0
          and same["max_abs_difference"] == 0 and same["decisions_equal"] and not same["families_differing"])
    first = list(decided["validation"])[0]
    rows_ = [json.loads(l) for l in ledger_ok.read_text(encoding="utf-8").splitlines()]
    for r in rows_:
        if r["kind"] == "screen_prefix" and r["config"]["word"] == first and r["config"]["variant"] == "A":
            r["result"]["boundary"] = beh(2, 2)
    changed = base / "screen-changed.jsonl"
    changed.write_text("".join(json.dumps(r) + "\n" for r in rows_), encoding="utf-8")
    diff = compare_screens.compare(ledger_ok, changed, m)
    check("screen_comparison_detects_a_changed_reading_and_eligibility",
          diff["rows_exactly_equal"] == diff["rows_common"] - 1 and diff["readings_changing_sense"] == 1
          and diff["changed_readings"] == [{"row": ["screen_prefix", "validation_pool", first, "A"], "path": "/boundary",
                                            "sense": [None, 0]}]
          and [f["family"] for f in diff["families_differing"]] == [f"validation_pool:{first}"] and not diff["decisions_equal"])
    rows_ = [json.loads(l) for l in ledger_ok.read_text(encoding="utf-8").splitlines()]
    for r in rows_:
        if r["kind"] == "screen_prefix" and r["config"]["word"] == first and r["config"]["variant"] == "B":
            r["result"]["boundary"] = beh(1.0, -1.0)  # weak -> conflicting; still unresolved, still not chosen
    changed = base / "screen-kind.jsonl"
    changed.write_text("".join(json.dumps(r) + "\n" for r in rows_), encoding="utf-8")
    diff = compare_screens.compare(ledger_ok, changed, m)
    fam = diff["families_differing"]
    check("screen_comparison_reports_a_change_of_unresolved_kind_alone",
          diff["decisions_equal"] and diff["readings_changing_sense"] == 0 and len(fam) == 1
          and fam[0]["chosen"] == ["A", "A"] and fam[0]["eligible"]["B"] == [True, True]
          and fam[0]["unresolved_kind"]["B"] == ["weak", "conflicting"])
    out = fresh("tampered_verdict")
    rewrite(out, "session/verdict.json", lambda v: v.update(qualifying_pairs=11))
    rc, res = run(out)
    check("adjudicate_catches_a_tampered_verdict", rc == 1 and res["decision_checks"]["verdict"] is False)
    out = fresh("duplicate")
    rewrite(out, "session/explore.jsonl", lambda rows: rows + [rows[0]])
    rc, res = run(out)
    check("adjudicate_rejects_duplicate_rows", rc == 1 and not res["valid"] and res["disposition"] == "invalid")

    def bad_digest(rows):
        rows[0]["config"]["family_sha256"] = "0" * 64
        return rows
    out = fresh("wrong_digest")
    rewrite(out, "session/validate.jsonl", bad_digest)
    rc, res = run(out)
    check("adjudicate_rejects_rows_not_bound_to_the_material", rc == 1 and problem(res, "family digest"))
    out = fresh("missing_rows")
    rewrite(out, "session/explore.jsonl", lambda rows: rows[:-5])
    rc, res = run(out)
    check("adjudicate_rejects_incomplete_coverage", rc == 1 and problem(res, "missing"))

    def bad_prefix(rows):
        for r in rows:
            if r["kind"] == "screen_prefix":
                r["config"]["prefix"] = "Something else."
                break
        return rows
    out = fresh("wrong_prefix")
    rewrite(out, "session/screen.jsonl", bad_prefix)
    rc, res = run(out)
    check("adjudicate_rejects_a_screen_row_with_another_prefix", rc == 1 and problem(res, "prefix row"))
    out = fresh("no_sums")
    (out / "SHA256SUMS").unlink()
    rc, _ = run(out)
    rc2, _ = run(out, "--onpod")
    check("sums_required_off_pod_but_not_on_pod", rc == 1 and rc2 == 0)
    out = fresh("bad_exit")
    (out / "steps.tsv").write_text(STEPS + "".join(f"{s}\t{int(s == 'phase2')}\tx\tx\t1\n"
                                                   for s in ("commit", "gpu", "pip", "phase2", "adjudicate-onpod")), encoding="utf-8")
    write_sums(out)
    rc, res = run(out)
    check("adjudicate_requires_a_clean_exit", rc == 1 and problem(res, "step phase2: expected exactly one record with exit 0"))
    out = fresh("duplicate_step")
    with open(out / "steps.tsv", "a", encoding="utf-8") as f:
        f.write("phase2\t1\tx\tx\t1\n")
    write_sums(out)
    rc, res = run(out)
    check("adjudicate_rejects_contradictory_step_records", rc == 1 and problem(res, "step phase2"))
    out = fresh("no_gpu_record")
    (out / "gpu.csv").unlink()
    write_sums(out)
    rc, res = run(out)
    check("adjudicate_requires_provenance_files", rc == 1 and problem(res, "gpu.csv"))
    out = fresh("wrong_model")
    rewrite(out, "session/session.json", lambda s: s["model"].update(revision="0" * 40))
    rc, res = run(out)
    check("adjudicate_requires_the_pinned_model", rc == 1 and problem(res, "model"))

    # v3: the induction is part of what the audit binds
    def wrong_null(rows):
        rows[0]["config"]["null_context"] = "It was a bright morning at the end of the week."
        return rows
    out = fresh("wrong_null_context")
    rewrite(out, "session/explore.jsonl", wrong_null)
    rc, res = run(out)
    check("v3_adjudicate_rejects_a_history_row_with_another_null_context",
          rc == 1 and res.get("disposition") == "invalid" and problem(res, "null context or span length"))
    def other_span(rows):
        r = next(r for r in rows if r["kind"] == "history_arm" and r["config"]["arm"] == "push1")
        r["config"]["span_tokens"] += 1
        return rows
    out = fresh("other_span")
    rewrite(out, "session/explore.jsonl", other_span)
    rc, res = run(out)
    check("v3_adjudicate_rejects_a_row_whose_span_differs_from_the_frozen_table",
          rc == 1 and res.get("disposition") == "invalid" and problem(res, "null context or span length"))
    out = fresh("no_induction")
    rewrite(out, "session/session.json", lambda s: s.pop("induction"))
    rc, res = run(out)
    check("v3_adjudicate_rejects_a_session_without_the_masked_induction",
          rc == 1 and res.get("disposition") == "invalid" and problem(res, "induction"))

    def push_row(rows):
        r = rows[0]["config"]
        for k in ("donor", "null_context", "span_tokens"):
            r.pop(k)
        r.update(kind="add", layers=[12, 13], alpha=1.0)
        return rows
    out = fresh("push_config_row")
    rewrite(out, "session/explore.jsonl", push_row)
    rc, res = run(out)
    check("v3_adjudicate_rejects_a_v2_push_configuration_row",
          rc == 1 and res.get("disposition") == "invalid" and problem(res, "unexpected"))

    def malformed_config(rows):
        rows[0]["config"].pop("donor")
        return rows
    def leaky_sham(word, config):
        arms = good_arms()
        if config["donor"] == 1:
            arms["sham"]["preN"]["probe"]["40"]["score"] += 1e-7
        return arms
    out = base / "instrument_failed"
    out.mkdir()
    synthetic_attempt(out, mpath, commit, explore_arms=leaky_sham)
    rc, res = run(out)
    check("v3_adjudicate_confirms_a_recorded_instrument_failure_without_validation",
          rc == 0 and res["valid"] and res["decisions_agree"] and res["disposition"] == "masked_instrument_failed"
          and not (out / "session/validate.jsonl").exists())
    out = fresh("malformed_config_row")
    rewrite(out, "session/explore.jsonl", malformed_config)
    rc, res = run(out)
    check("adjudicate_reports_a_malformed_configuration_without_crashing",
          rc == 1 and res.get("disposition") == "invalid" and problem(res, "malformed configuration"))

    def fail_gate(rows):
        for r in rows:
            if r["config"]["arm"] == "push0":
                r["result"]["preN"]["behaviour"] = beh(0.1, 0.1)
        return rows
    out = fresh("stray_validation")
    rewrite(out, "session/explore.jsonl", fail_gate)
    rc, res = run(out)
    check("adjudicate_rejects_a_validation_ledger_the_decisions_do_not_run", rc == 1 and problem(res, "validate: ledger present"))

    # result form (review round 2, finding 2)
    def drop_pre(rows):
        for r in rows:
            if r["kind"] == "history_arm":
                del r["result"]["pre"]
        return rows
    out = fresh("no_bare_prefix_reading")
    rewrite(out, "session/explore.jsonl", drop_pre)
    rc, res = run(out)
    check("adjudicate_rejects_rows_missing_a_reading", rc == 1 and problem(res, "explore: ") and problem(res, "malformed"))

    def drop_scores(rows):
        for r in rows:
            if r["kind"] == "history_arm":
                for probe in r["result"]["pre"]["probe"].values():
                    del probe["score"]
        return rows
    out = fresh("no_probe_scores")
    rewrite(out, "session/explore.jsonl", drop_scores)
    rc, res = run(out)
    check("adjudicate_rejects_probe_records_without_a_score",
          rc == 1 and res["decision_checks"].get("selection") is not False and problem(res, "malformed"))

    def one_question(rows):
        for r in rows:
            if r["kind"] == "history_arm":
                for reading_ in r["result"].values():
                    reading_["behaviour"] = reading_["behaviour"][:1]
        return rows
    out = fresh("one_question")
    rewrite(out, "session/validate.jsonl", one_question)
    sdir = out / "session"
    e = json.loads((sdir / "screen-decision.json").read_text(encoding="utf-8"))
    s = json.loads((sdir / "selection.json").read_text(encoding="utf-8"))
    rows = [json.loads(l) for l in (sdir / "validate.jsonl").read_text(encoding="utf-8").splitlines()]
    v = rules.verdict(rows, list(e["validation"]), s["selected"], e["calibration"])
    rewrite(out, "session/verdict.json", lambda old: (old.clear(), old.update(v)))
    rc, res = run(out)
    check("adjudicate_rejects_readings_with_one_question_even_when_decisions_agree",
          v["passed"] and rc == 1 and res["decision_checks"].get("verdict") is not False and problem(res, "validate: ")
          and problem(res, "malformed"))
    out = fresh("broken_line")
    with open(out / "session/screen.jsonl", "a", encoding="utf-8") as f:
        f.write("{not json\n")
    write_sums(out)
    rc, res = run(out)
    check("adjudicate_writes_an_invalid_result_on_unreadable_input",
          rc == 1 and res.get("disposition") == "invalid" and problem(res, "could not complete"))

    # freeze binding and chronology (review round 2, finding 3)
    parent = subprocess.check_output(["git", "rev-parse", "HEAD~1"], cwd=clone, text=True).strip()
    rc, res = run(fresh("other_freeze"), frozen=parent)
    check("adjudicate_requires_the_frozen_commit", rc == 1 and problem(res, "not the frozen commit"))
    rules_path = clone / "pilot/sprint/phase2/rules.py"
    original = rules_path.read_bytes()
    rules_path.write_bytes(original + b"# changed after the freeze\n")
    try:
        rc, res = run(fresh("changed_code"))
    finally:
        rules_path.write_bytes(original)
    check("adjudicate_rejects_code_that_differs_from_the_freeze", rc == 1 and problem(res, "rules.py differs from the frozen commit"))
    out = fresh("out_of_order")
    rewrite(out, "session/session.json", lambda s: s["stages"].update(explore=TIMES[1]))
    rc, res = run(out)
    check("adjudicate_rejects_stages_out_of_order", rc == 1 and problem(res, "out of order"))
    out = fresh("missing_stage")
    rewrite(out, "session/session.json", lambda s: s["stages"].pop("validate"))
    rc, res = run(out)
    check("adjudicate_rejects_a_stage_record_that_differs_from_the_decisions", rc == 1 and problem(res, "differ from the stages"))

    # roles lock on a fault retry (v2, review round 1, finding 1)
    import phase2
    check("no_roles_lock_at_the_frozen_commit_under_check", phase2.load_roles_lock(clone / "pilot/sprint/phase2/roles-lock.json") is None)
    # The earlier attempt's valid allocation is locked. In the retry's screen the first validation word turns
    # ineligible, so the pool word explored before the fault would move into validation (v2, review round 2).
    pool_explored = next(w for w, g in decided["exploration_groups"].items() if g == "validation_pool")
    dropped = next(iter(decided["validation"]))
    lock = {"from_attempt": "synthetic", "exploration": decided["exploration"], "validation": decided["validation"]}
    lock_path = clone / "pilot/sprint/phase2/roles-lock.json"
    lock_path.write_text(json.dumps(lock, indent=1) + "\n", encoding="utf-8", newline="\n")
    g = ["git", "-c", "user.name=phase2-check", "-c", "user.email=phase2-check@invalid"]
    subprocess.run(g + ["add", "-A"], cwd=clone, check=True, capture_output=True)
    subprocess.run(g + ["commit", "-q", "-m", "roles lock after a faulted attempt"], cwd=clone, check=True, capture_output=True)
    locked = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=clone, text=True).strip()
    check("roles_lock_is_read_from_the_repository", phase2.load_roles_lock(lock_path) == lock)

    def locked_attempt(name, lock_, ineligible=()):
        out_ = base / name
        out_.mkdir()
        synthetic_attempt(out_, mpath, locked, lock_, ineligible)
        return out_
    rc, res = run(locked_attempt("lock_kept", lock), frozen=locked)
    check("retry_with_the_locked_roles_proceeds",
          rc == 0 and res["disposition"] == "validation_passed" and res["roles_lock"] == lock)
    out = locked_attempt("lock_migrating", lock, ineligible={dropped})
    retry = json.loads((out / "session/screen-decision.json").read_text(encoding="utf-8"))
    rc, res = run(out, frozen=locked)
    check("retry_whose_explored_pool_word_would_enter_validation_stops_after_the_screen",
          pool_explored in retry["validation"] and pool_explored not in retry["exploration"] and dropped not in retry["validation"]
          and rc == 0 and res["disposition"] == "roles_changed_on_retry" and res["decision_checks"]["roles"]
          and not (out / "session/explore.jsonl").exists())
    rc, res = run(locked_attempt("lock_ignored", None, ineligible={dropped}), frozen=locked)
    check("adjudicate_rejects_a_retry_that_ignored_the_roles_lock",
          rc == 1 and problem(res, "roles lock differs") and res["disposition"] == "invalid")
    subprocess.run(["git", "checkout", "-q", commit], cwd=clone, check=True, capture_output=True)


SHIM = """#!/usr/bin/env bash
# Stands in for the pod's Python in the model-free check of run_phase2.sh: phase2.py is replaced by a synthetic
# session writer that uses phase2.prepare_out, and pip freeze by a fixed listing (the local test venv may have no
# pip; the pod's venv is seeded with it); every other command runs on the real interpreter.
if [ "$1" = "-B" ] && [ "$2" = "pilot/sprint/phase2/phase2.py" ]; then shift 2; exec "{real}" -B "{fake}" "$@"; fi
if [ "$1" = "-m" ] && [ "$2" = "pip" ]; then echo "synthetic==0"; exit "${{FAKE_PIP_EXIT:-0}}"; fi
exec "{real}" "$@"
"""

FAKE_PHASE2 = """import os, subprocess, sys
from pathlib import Path
sys.path[:0] = [str(Path.cwd() / "pilot/sprint/phase2"), str(Path.cwd() / "pilot/sprint")]
import check_phase2, phase2
model, material, out = sys.argv[1:4]
sdir = phase2.prepare_out(out)
check_phase2.write_session(sdir, Path(material), subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip())
sys.exit(int(os.environ.get("FAKE_PHASE2_EXIT", "0")))
"""

NVIDIA_SMI = """#!/usr/bin/env bash
echo "name, driver_version, memory.total"
echo "synthetic, 0, 0 MiB"
"""


def check_wrapper(clone, commit, base):
    """run_phase2.sh end to end without a model (review round 2, finding 1): its guards, the attempt layout it shares
    with phase2.py, step records, failure propagation, the on-pod adjudication and the checksums."""
    import phase2
    d = base / "used"
    d.mkdir()
    (d / "x").write_text("x", encoding="utf-8")
    try:
        phase2.prepare_out(d)
        refused = False
    except SystemExit:
        refused = True
    check("phase2_refuses_a_non_empty_session_directory", refused and phase2.prepare_out(base / "new" / "session").is_dir())
    bash = shutil.which("bash")
    check("run_script_parses", subprocess.run([bash, "-n", str(clone / "pilot/sprint/phase2/run_phase2.sh")]).returncode == 0)
    tools = base / "tools"
    tools.mkdir()
    fake = tools / "fake_phase2.py"
    fake.write_text(FAKE_PHASE2, encoding="utf-8", newline="\n")
    shim = tools / "python-shim"
    shim.write_text(SHIM.format(real=Path(sys.executable).as_posix(), fake=fake.as_posix()), encoding="utf-8", newline="\n")
    (tools / "nvidia-smi").write_text(NVIDIA_SMI, encoding="utf-8", newline="\n")
    for p in tools.iterdir():
        p.chmod(0o755)
    env = {**os.environ, "PY": shim.as_posix(), "PATH": str(tools) + os.pathsep + os.environ.get("PATH", "")}

    def wrapper(out, **extra):
        r = subprocess.run([bash, "pilot/sprint/phase2/run_phase2.sh", commit, out.as_posix()], cwd=clone,
                           env={**env, **extra}, capture_output=True, text=True, timeout=900)
        steps = {}
        if (out / "steps.tsv").exists():
            for line in (out / "steps.tsv").read_text(encoding="utf-8").splitlines()[1:]:
                f = line.split("\t")
                steps[f[0]] = f[1]
        return r, steps

    out = base / "attempt"
    r, steps = wrapper(out)
    adj = subprocess.run([sys.executable, "-B", str(clone / "pilot/sprint/phase2/adjudicate.py"), str(out),
                          str(clone / "pilot/sprint/phase2/phase2-material-v1.json"), "--frozen", commit],
                         capture_output=True, text=True)
    offpod = json.loads((out / "adjudication-offpod.json").read_text(encoding="utf-8")) if (out / "adjudication-offpod.json").exists() else {}
    if r.returncode != 0 or adj.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:], adj.stdout[-3000:], sep="\n")
    check("run_script_runs_end_to_end_without_a_model",
          r.returncode == 0 and steps == {"commit": "0", "gpu": "0", "pip": "0", "phase2": "0", "adjudicate-onpod": "0"}
          and (out / "session/session.json").is_file() and (out / "SHA256SUMS").is_file())
    check("off_pod_adjudication_passes_the_run_script_attempt",
          adj.returncode == 0 and offpod.get("passed") and offpod.get("disposition") == "validation_passed")
    r, _ = wrapper(out)
    check("run_script_refuses_a_used_attempt_directory", r.returncode == 2)
    out = base / "attempt-failed"
    r, steps = wrapper(out, FAKE_PHASE2_EXIT="3")
    onpod = json.loads((out / "adjudication-onpod.json").read_text(encoding="utf-8")) if (out / "adjudication-onpod.json").exists() else {}
    check("run_script_propagates_a_failed_step_and_keeps_diagnostics",
          r.returncode == 1 and steps.get("phase2") == "3" and steps.get("adjudicate-onpod") == "1"
          and onpod.get("passed") is False and (out / "SHA256SUMS").is_file())
    out = base / "attempt-no-provenance"
    r, steps = wrapper(out, FAKE_PIP_EXIT="1")
    onpod = json.loads((out / "adjudication-onpod.json").read_text(encoding="utf-8")) if (out / "adjudication-onpod.json").exists() else {}
    check("run_script_records_a_failed_provenance_command",
          r.returncode == 1 and steps.get("pip") == "1" and steps.get("phase2") == "0"
          and any("step pip" in x for x in onpod.get("audit_problems", [])))


# ---------------------------------------------------------------------------------------------------- tiny model

def check_tiny_session():
    import check_harness
    import masked
    import phase2
    from harness import Ledger
    h = check_harness.tiny()
    m = json.loads(MATERIAL.read_text(encoding="utf-8"))
    n = len(h.layers)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        phase2.screen(h, m, Ledger(out / "screen.jsonl"), limit=2)
        rows = phase2.read_rows(out / "screen.jsonl")
        prefix_rows = [r for r in rows if r["kind"] == "screen_prefix"]
        check("tiny_screen_rows", sum(r["kind"] == "screen_family" for r in rows) == 4 and len(prefix_rows) == 12)
        check("tiny_screen_reads_the_boundary_and_donor_histories",
              all(set(r["result"]) == {"pre", "boundary", "post", "donors"} and len(r["result"]["donors"]) == 2
                  and all(len(g) == 2 for g in r["result"]["donors"]) and r["config"]["neutral"] == NEUTRAL
                  for r in prefix_rows))
        e = rules.eligibility(rows, m["validation_order"], n)
        check("tiny_eligibility_runs", len(e["families"]) == 4)
        import adjudicate
        from explore_histories import probe_layers
        sel = rules.selection_layers(n)
        check("tiny_screen_results_pass_the_audit_form",
              all(adjudicate.screen_family_ok(r["result"], sel) for r in rows if r["kind"] == "screen_family")
              and all(adjudicate.screen_prefix_ok(r["result"], sel) for r in prefix_rows))
        fams = phase2.families_for(m, {m["exploration"][0]["word"]: "B"})
        check("chosen_variant_becomes_the_prefix", fams[0]["prefix"] == m["exploration"][0]["prefixes"]["B"])
        configs = rules.configurations(n)[:2]
        phase2.sweep(h, fams, Ledger(out / "explore.jsonl"), configs)
        rows = phase2.read_rows(out / "explore.jsonl")
        arms = [r for r in rows if r["kind"] == "history_arm"]
        check("tiny_sweep_reads_boundary_and_bridged_clues",
              len(arms) == 10 and all(set(r["result"]) == {"pre", "preN", "postN0", "postN1"} for r in arms)
              and all(r["config"]["bridge"] == NEUTRAL for r in arms))
        check("tiny_sweep_results_pass_the_audit_form",
              all(adjudicate.history_ok(r["result"], probe_layers(n)) and r["config"]["probe_layers"] == probe_layers(n)
                  for r in arms))
        word = fams[0]["word"]
        layers = rules.selection_layers(n)
        cal = rules.probe_calibration([[{"probe": {str(l): 0.5 for l in layers}}] * 2,
                                       [{"probe": {str(l): -0.5 for l in layers}}] * 2], layers)
        s = rules.selection(rows, [word], n, {word: cal})
        check("tiny_selection_runs", s["selected"]["layer"] in layers and not s["gate_passed"])
        check("tiny_masked_instrument_holds_on_the_model",
              s["instrument"] == {"sham_exact": [2, 2], "push_boundary_differs_from_clean": [4, 4], "ok": True})
        v = rules.verdict(rows, [word], {"config": configs[0], "layer": layers[0]}, {word: cal})
        check("tiny_verdict_runs", v["pairs"] == 2 and not v["passed"])
        sham = [r for r in arms if r["config"]["arm"] == "sham"]
        clean = [r for r in arms if r["config"]["arm"] == "clean"]
        check("tiny_sham_equals_clean", all(x["result"] == clean[0]["result"] for x in sham))
        by = {(r["config"]["donor"], r["config"]["arm"]): r["result"] for r in arms}
        check("tiny_masked_contexts_move_the_boundary",
              all(by[(d, a)]["preN"] != by[(d, "clean")]["preN"] for d in (0, 1) for a in ("push0", "push1", "norm"))
              and by[(0, "push0")]["preN"] != by[(1, "push0")]["preN"])
        check("tiny_masked_rows_carry_null_context_and_span",
              all(r["config"]["null_context"] == masked.NULL_CONTEXT
                  and r["config"]["span_tokens"] == SPANS[r["config"]["word"]] for r in arms))
        replace = [c for c in rules.push_configurations(n) if c["kind"] == "replace"][:1]
        phase2.sweep(h, fams, Ledger(out / "replace.jsonl"), replace)
        check("tiny_v2_push_sweep_still_runs",
              len([r for r in phase2.read_rows(out / "replace.jsonl") if r["kind"] == "history_arm"]) == 5)
        try:
            phase2.sweep(h, fams, Ledger(out / "mixed.jsonl"), [rules.configurations(n)[0], replace[0]])
            mixed = False
        except ValueError:
            mixed = True
        check("sweep_refuses_mixed_inductions", mixed)

        # the mask is what keeps the context from later tokens: without it, the sham no longer equals clean, so the
        # pair rule's sham condition fails every pair (a mask that does not take effect is caught at run time)
        fam = masked.Family(h, fams[0])
        rest = fams[0]["prefix"] + " " + NEUTRAL
        clean_r = fam.read("clean", 0, rest, h.prototypes(fams[0]["anchors"], probe_layers(n)))
        forward = h.forward
        h.forward = lambda ids, **kw: forward(ids, **{k: v for k, v in kw.items() if k != "allowed"})
        try:
            broken = fam.read("sham", 0, rest, h.prototypes(fams[0]["anchors"], probe_layers(n)))
        finally:
            h.forward = forward
        check("broken_mask_makes_sham_differ_from_clean", broken != clean_r)
        # and the whole chain names it: a sweep with the mask dropped fails the instrument check, so the disposition
        # is masked_instrument_failed, where the working mask's sweep above held (review round 1, finding 1)
        h.forward = lambda ids, **kw: forward(ids, **{k: v for k, v in kw.items() if k != "allowed"})
        try:
            phase2.sweep(h, fams, Ledger(out / "broken.jsonl"), configs)
        finally:
            h.forward = forward
        s_broken = rules.selection(phase2.read_rows(out / "broken.jsonl"), [word], n, {word: cal})
        check("broken_mask_sweep_is_a_masked_instrument_failure",
              s_broken["instrument"]["sham_exact"] == [0, 2] and not s_broken["instrument"]["ok"]
              and rules.disposition({"enough_exploration": True, "enough_validation": True}, s_broken)
              == "masked_instrument_failed")


def check_masked():
    """masked.py without a model run: the attention structure, and every layout of the material on the pinned tokenizer."""
    import torch
    import check_harness
    import masked
    ids, allowed = masked.assemble(head=[1, 2], context=[7, 8], tail=[10, 11, 12, 13], prefix_tokens=2, span=4,
                                   mode="prefix", pad=0)
    check("masked_sequence_layout", ids == [1, 2, 0, 0, 7, 8, 10, 11, 12, 13])
    pads, ctx, prefix, later = [2, 3], [4, 5], [6, 7], [8, 9]
    check("masked_pads_unseen", all(not allowed[r, c] for c in pads for r in range(10) if r != c)
          and all(allowed[c, c] for c in pads))
    check("masked_context_seen_by_prefix_only", all(allowed[r, c] for r in prefix for c in ctx)
          and not any(allowed[r, c] for r in later for c in ctx) and allowed[5, 4] and allowed[4, 0])
    check("masked_rest_is_causal", all(allowed[r, c] == (c <= r) for r in range(10) for c in range(10)
                                       if c not in pads + ctx))
    _, sham = masked.assemble([1, 2], [7, 8], [10, 11, 12, 13], 2, 4, "none", 0)
    check("masked_sham_hides_context_from_prefix", not any(sham[r, c] for r in prefix + later for c in ctx))
    _, clean = masked.assemble([1, 2], [], [10, 11, 12, 13], 2, 4, "prefix", 0)
    check("masked_clean_is_pads_only", not any(clean[r, c] for r in prefix + later for c in [2, 3, 4, 5]))
    try:
        masked.assemble([1], [7, 8, 9], [10], 1, 2, "prefix", 0)
        long_ok = False
    except ValueError:
        long_ok = True
    check("masked_refuses_context_longer_than_span", long_ok)
    from harness import Harness
    h = check_harness.tiny()
    try:
        h.forward([1, 2, 3], allowed=torch.ones((3, 3), dtype=torch.bool))
        future = False
    except ValueError:
        future = True
    check("forward_refuses_a_noncausal_mask", future)
    m = json.loads(MATERIAL.read_text(encoding="utf-8"))
    n_layouts, spans = 0, []
    for g in ("exploration", "validation_pool"):
        for f in m[g]:
            for v in rules.VARIANTS:
                fam = masked.Family(h, {**f, "prefix": f["prefixes"][v]})
                spans.append(fam.span)
                b = fam.prefix + " " + NEUTRAL
                for rest in (fam.prefix, b, *(b + " " + c for c in f["clues"])):
                    prompts = [None] + [f"{q}\nA. {x}\nB. {y}\nAnswer with only A or B."
                                        for q, a, bb in f["questions"] for x, y in ((a, bb), (bb, a))]
                    for prompt in prompts:
                        fam.pieces(rest, prompt)
                        n_layouts += 1
    check("masked_layouts_valid_for_all_material", n_layouts == 48 * 3 * 4 * 5 and min(spans) >= 1)
    table = json.loads(masked.SPANS.read_text(encoding="utf-8"))
    words = [f["word"] for g in ("exploration", "validation_pool") for f in m[g]]
    check("masked_span_table_matches_the_pinned_tokenizer",
          table["null_context"] == masked.NULL_CONTEXT and sorted(table["spans"]) == sorted(words)
          and spans == [table["spans"][w] for w in words for _ in rules.VARIANTS]
          and table["material_lf_sha256"] == hashlib.sha256(MATERIAL.read_bytes().replace(b"\r\n", b"\n")).hexdigest())
    try:
        masked.Family(h, {**m["exploration"][0], "prefix": m["exploration"][0]["prefixes"]["A"], "word": "not-a-word"})
        refused = False
    except ValueError:
        refused = True
    check("masked_family_refuses_a_span_outside_the_frozen_table", refused)

    # The 32B's sliding/full layer mix in BF16, through masked.assemble and Harness.forward, under eager attention (as
    # the harness loads) and sdpa: a context masked from every later row leaves those rows bit-identical to a
    # pads-only span, and a context visible to the prefix changes them.
    from transformers import AutoConfig, AutoModelForCausalLM
    cfg = AutoConfig.from_pretrained(check_harness.TOKENIZER, local_files_only=True)
    mix = list(cfg.layer_types[:8])
    cfg.update({"hidden_size": 64, "intermediate_size": 128, "num_hidden_layers": 8, "num_attention_heads": 4,
                "num_key_value_heads": 4, "head_dim": 16})
    cfg.layer_types = mix
    tok = h.tokenizer
    text = h.ids("Passage:\nThe farm collected rainwater for the dry season. The tank was nearly empty. "
                 "Nobody said anything for a while.")
    head, context, tail = text[:3], text[3:13], text[13:]
    exact = {}
    for impl in ("eager", "sdpa"):
        torch.manual_seed(0)
        hb = Harness(AutoModelForCausalLM.from_config(cfg, attn_implementation=impl).to(torch.bfloat16), tok)
        reads = {}
        for name, ctx_, mode in (("clean", [], "prefix"), ("sham", context, "none"), ("push", context, "prefix")):
            ids_, allowed_ = masked.assemble(head, ctx_, tail, 6, 12, mode, tok.eos_token_id)
            t0 = len(head) + 12
            captured, scores = hb.forward(ids_, capture={7: tuple(range(t0, len(ids_)))}, score=True, allowed=allowed_)
            reads[name] = (captured[7], scores)
        exact[impl] = (torch.equal(reads["sham"][0], reads["clean"][0]) and torch.equal(reads["sham"][1], reads["clean"][1])
                       and not torch.equal(reads["push"][1], reads["clean"][1]))
    check("masked_sham_bit_exact_in_bf16_with_the_32b_layer_mix",
          {"sliding_attention", "full_attention"} <= set(mix) and cfg.sliding_window >= 4096 and all(exact.values()))


def remove_tree(path):
    def retry(func, p, _):
        os.chmod(p, stat.S_IWRITE)  # git's object files are read-only on Windows
        func(p)
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=retry)
    else:
        shutil.rmtree(path, onerror=retry)


def main():
    check_rules()
    check_material()
    check_roles_lock()
    base = Path(tempfile.mkdtemp(prefix="phase2-check-"))
    try:
        clone, commit = frozen_clone(base)
        check_adjudicate(clone, commit, base)
        check_wrapper(clone, commit, base)
    finally:
        remove_tree(base)
    check_masked()
    check_tiny_session()
    print(f"{len(PASSED)} checks passed")


if __name__ == "__main__":
    main()
