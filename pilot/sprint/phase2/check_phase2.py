"""Software checks for the Phase 2 session (docs/sprint-phase2-v1.md, revision 2): the decision rules on synthetic
ledgers, the material, the adjudicator's execution audit on a synthetic session, and the model steps end to end on a
tiny random OLMo-3 model on the CPU (software only; no 32B output).
Usage: python -B pilot/sprint/phase2/check_phase2.py
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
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
    return {"behaviour": beh(*m), "probe": {str(l): {"score": score} for l in LAYERS64}}


def arm(early, early_score, post0, post1):
    return {"pre": reading(early, early_score), "preN": reading(early, early_score),
            "postN0": reading(post0, 0.1), "postN1": reading(post1, -0.1)}


def good_arms():
    clean = arm((0.1, -0.1), 0.0, (3.0, 3.0), (-3.0, -3.0))
    return {"clean": clean, "sham": copy.deepcopy(clean), "norm": arm((0.2, -0.2), 0.01, (3.0, 3.0), (-3.0, -3.0)),
            "push0": arm((2.0, 2.0), 0.3, (3.5, 3.5), (-2.5, -2.5)),
            "push1": arm((-2.0, -2.0), -0.3, (2.5, 2.5), (-3.5, -3.5))}


def history_rows(word, config, arms, family_sha256=None):
    return [{"kind": "history_arm", "config": {"word": word, "arm": a, **config, "probe_layers": LAYERS64,
                                               "family_sha256": family_sha256, "bridge": NEUTRAL},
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
    spans = [(c["layers"][0], c["layers"][-1], len(c["layers"]), c["kind"], c["alpha"]) for c in rules.configurations(64)]
    check("twelve_configurations_on_64_layers", spans == [
        (12, 19, 8, "add", 0.5), (12, 19, 8, "add", 1.0), (12, 19, 8, "add", 1.5), (12, 19, 8, "replace", 1.0),
        (8, 15, 8, "add", 1.0), (8, 15, 8, "add", 1.5), (4, 11, 8, "add", 1.0), (0, 7, 8, "add", 1.0),
        (10, 10, 1, "add", 1.0), (10, 10, 1, "add", 2.0), (14, 14, 1, "add", 1.0), (14, 14, 1, "add", 2.0)])
    check("selection_layers_32_40_48", rules.selection_layers(64) == [32, 40, 48])
    sys.path.insert(0, str(HERE.parent))
    import explore_histories
    check("selection_layers_are_probe_layers", set(rules.selection_layers(64)) <= set(explore_histories.probe_layers(64))
          and set(rules.selection_layers(8)) <= set(explore_histories.probe_layers(8)))
    check("configurations_nonempty_on_8_layers", all(c["layers"] for c in rules.configurations(8)))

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
          list(e["validation"]) == ["p8", "p7", "p6", "p5", "p4", "p3"] and list(e["reserve"]) == ["p1", "p0"]
          and set(e["calibration"]) == {"x1", "x2", "x3", "p0", "p1", "p3", "p4", "p5", "p6", "p7", "p8"})
    check("too_few_exploration_families_flagged", not e["enough_exploration"] and e["enough_validation"])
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
    rows = [r for w in words for r in history_rows(w, configs[3], good_arms())]
    rows += [r for w in words[:3] for r in history_rows(w, configs[0], good_arms())]
    s = rules.selection(rows, words, 64, cal)
    check("selection_most_pairs", s["selected"]["config"] == configs[3] and s["selected"]["layer"] == 32
          and s["selected"]["pairs"] == 8)
    check("gate_threshold_three_quarters", s["gate_needed"] == math.ceil(0.75 * 8) and s["gate_passed"])
    check("selection_uses_each_familys_calibration",
          rules.selection(rows, words, 64, {**cal, "a": None, "b": None})["selected"]["pairs"] == 4)
    rows = []
    for w in words:
        rows += history_rows(w, configs[5], good_arms())
        one = good_arms()
        one["push0"]["postN1"]["behaviour"] = beh(1, 1)
        rows += history_rows(w, configs[6], one if w != "a" else good_arms())
    check("selection_tie_on_pairs_prefers_earlier", rules.selection(rows, words, 64, cal)["selected"]["config"] == configs[5])
    rows = []
    for w in words:
        quiet = good_arms()
        quiet["norm"]["preN"]["behaviour"] = beh(0.1, -0.1)
        rows += history_rows(w, configs[0], good_arms()) + history_rows(w, configs[7], quiet)
    check("selection_tie_prefers_smaller_norm_shift", rules.selection(rows, words, 64, cal)["selected"]["config"] == configs[7])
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
          and rules.disposition(e_ok, {"gate_passed": True}, {"passed": True}, valid=False) == "invalid")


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

def write_sums(out):
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  ./{p.relative_to(out).as_posix()}"
             for p in sorted(out.rglob("*")) if p.is_file() and p.name != "SHA256SUMS" and not p.name.startswith("adjudication-offpod")]
    (out / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")


def synthetic_session(out, material_path, commit):
    """A complete, consistent synthetic session directory for the adjudicator."""
    sys.path.insert(0, str(ROOT / "pilot/screen_olmo"))
    from olmo_profile import SPEC_32B
    from harness import digest
    import phase2
    m = json.loads(Path(material_path).read_text(encoding="utf-8"))
    screen = []
    eligible = {f["word"] for f in m["exploration"][:5]} | set(m["validation_order"][:7])
    for g in ("exploration", "validation_pool"):
        for f in m[g]:
            variants = AMB if f["word"] in eligible else {v: ((3, 3), ((2, 2), (-2, -2))) for v in "ABC"}
            screen += screen_rows(g, f["word"], variants=variants, family_sha256=digest(f), family=f)
    e = rules.eligibility(screen, m["validation_order"], 64)
    explore = []
    for f in phase2.families_for(m, "exploration", e["exploration"]):
        for c in rules.configurations(64):
            explore += history_rows(f["word"], c, good_arms(), digest(f))
    s = rules.selection(explore, sorted(e["exploration"]), 64, e["calibration"])
    validate = []
    for f in phase2.families_for(m, "validation_pool", e["validation"]):
        validate += history_rows(f["word"], s["selected"]["config"], good_arms(), digest(f))
    v = rules.verdict(validate, list(e["validation"]), s["selected"], e["calibration"])

    def dump(name, rows_):
        (out / name).write_text("".join(json.dumps(r) + "\n" for r in rows_), encoding="utf-8")
    dump("screen.jsonl", screen)
    dump("explore.jsonl", explore)
    dump("validate.jsonl", validate)
    session = {"commit": commit, "tree_clean": True, "material_sha256": digest(m), "n_layers": 64,
               "model": {"model": SPEC_32B["model"], "revision": SPEC_32B["revision"], "files_sha256": SPEC_32B["files"]},
               "ended_utc": "x", "disposition": rules.disposition(e, s, v)}
    for name, value in (("screen-decision.json", e), ("selection.json", s), ("verdict.json", v), ("session.json", session)):
        (out / name).write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8")
    (out / "steps.tsv").write_text("step\texit\tstart_utc\tend_utc\tseconds\nphase2\t0\tx\tx\t1\n", encoding="utf-8")
    write_sums(out)


def check_adjudicate():
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    at_head = subprocess.check_output(["git", "show", f"{commit}:pilot/sprint/phase2/phase2-material-v1.json"],
                                      cwd=ROOT, text=True, encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        mpath = base / "material.json"
        mpath.write_text(at_head, encoding="utf-8")

        def fresh(name):
            out = base / name
            out.mkdir()
            synthetic_session(out, mpath, commit)
            return out

        def run(out, *extra):
            r = subprocess.run([sys.executable, "-B", str(HERE / "adjudicate.py"), str(out), str(mpath), *extra],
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

        rc, res = run(fresh("ok"))
        check("adjudicate_passes_a_complete_consistent_session",
              rc == 0 and res.get("valid") and res.get("disposition") == "validation_passed")
        out = fresh("tampered_verdict")
        rewrite(out, "verdict.json", lambda v: v.update(qualifying_pairs=11))
        rc, res = run(out)
        check("adjudicate_catches_a_tampered_verdict", rc == 1 and res["decision_checks"]["verdict"] is False)
        out = fresh("duplicate")
        rewrite(out, "explore.jsonl", lambda rows: rows + [rows[0]])
        rc, res = run(out)
        check("adjudicate_rejects_duplicate_rows", rc == 1 and not res["valid"] and res["disposition"] == "invalid")

        def bad_digest(rows):
            rows[0]["config"]["family_sha256"] = "0" * 64
            return rows
        out = fresh("wrong_digest")
        rewrite(out, "validate.jsonl", bad_digest)
        rc, res = run(out)
        check("adjudicate_rejects_rows_not_bound_to_the_material", rc == 1 and any("family digest" in p for p in res["audit_problems"]))
        out = fresh("missing_rows")
        rewrite(out, "explore.jsonl", lambda rows: rows[:-5])
        rc, res = run(out)
        check("adjudicate_rejects_incomplete_coverage", rc == 1 and any("missing" in p for p in res["audit_problems"]))

        def bad_prefix(rows):
            for r in rows:
                if r["kind"] == "screen_prefix":
                    r["config"]["prefix"] = "Something else."
                    break
            return rows
        out = fresh("wrong_prefix")
        rewrite(out, "screen.jsonl", bad_prefix)
        rc, res = run(out)
        check("adjudicate_rejects_a_screen_row_with_another_prefix", rc == 1 and any("prefix row" in p for p in res["audit_problems"]))
        out = fresh("no_sums")
        (out / "SHA256SUMS").unlink()
        rc, _ = run(out)
        rc2, _ = run(out, "--onpod")
        check("sums_required_off_pod_but_not_on_pod", rc == 1 and rc2 == 0)
        out = fresh("bad_exit")
        (out / "steps.tsv").write_text("step\texit\tstart_utc\tend_utc\tseconds\nphase2\t1\tx\tx\t1\n", encoding="utf-8")
        write_sums(out)
        rc, res = run(out)
        check("adjudicate_requires_a_clean_exit", rc == 1 and "phase2 step did not exit 0" in res["audit_problems"])
        out = fresh("wrong_model")
        rewrite(out, "session.json", lambda s: s["model"].update(revision="0" * 40))
        rc, res = run(out)
        check("adjudicate_requires_the_pinned_model", rc == 1 and any("model" in p for p in res["audit_problems"]))
        def fail_gate(rows):
            for r in rows:
                if r["config"]["arm"] == "push0":
                    r["result"]["preN"]["behaviour"] = beh(0.1, 0.1)
            return rows
        out = fresh("stray_validation")
        rewrite(out, "explore.jsonl", fail_gate)
        rc, res = run(out)
        check("adjudicate_rejects_a_validation_ledger_the_decisions_do_not_run",
              rc == 1 and any("validate: ledger present" in p for p in res["audit_problems"]))
    r = subprocess.run(["bash", "-n", str(HERE / "run_phase2.sh")], capture_output=True, text=True)
    check("run_script_parses", r.returncode == 0)


# ---------------------------------------------------------------------------------------------------- tiny model

def check_tiny_session():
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
        prefix_rows = [r for r in rows if r["kind"] == "screen_prefix"]
        check("tiny_screen_rows", sum(r["kind"] == "screen_family" for r in rows) == 4 and len(prefix_rows) == 12)
        check("tiny_screen_reads_the_boundary_and_donor_histories",
              all(set(r["result"]) == {"pre", "boundary", "post", "donors"} and len(r["result"]["donors"]) == 2
                  and all(len(g) == 2 for g in r["result"]["donors"]) and r["config"]["neutral"] == NEUTRAL
                  for r in prefix_rows))
        e = rules.eligibility(rows, m["validation_order"], n)
        check("tiny_eligibility_runs", len(e["families"]) == 4)
        fams = phase2.families_for(m, "exploration", {m["exploration"][0]["word"]: "B"})
        check("chosen_variant_becomes_the_prefix", fams[0]["prefix"] == m["exploration"][0]["prefixes"]["B"])
        configs = rules.configurations(n)[:2]
        phase2.sweep(h, fams, Ledger(out / "explore.jsonl"), configs)
        rows = phase2.read_rows(out / "explore.jsonl")
        arms = [r for r in rows if r["kind"] == "history_arm"]
        check("tiny_sweep_reads_boundary_and_bridged_clues",
              len(arms) == 10 and all(set(r["result"]) == {"pre", "preN", "postN0", "postN1"} for r in arms)
              and all(r["config"]["bridge"] == NEUTRAL for r in arms))
        word = fams[0]["word"]
        layers = rules.selection_layers(n)
        cal = rules.probe_calibration([[{"probe": {str(l): 0.5 for l in layers}}] * 2,
                                       [{"probe": {str(l): -0.5 for l in layers}}] * 2], layers)
        s = rules.selection(rows, [word], n, {word: cal})
        check("tiny_selection_runs", s["selected"]["layer"] in layers and not s["gate_passed"])
        v = rules.verdict(rows, [word], {"config": configs[0], "layer": layers[0]}, {word: cal})
        check("tiny_verdict_runs", v["pairs"] == 2 and not v["passed"])
        sham = [r for r in arms if r["config"]["arm"] == "sham"]
        clean = [r for r in arms if r["config"]["arm"] == "clean"]
        check("tiny_sham_equals_clean", all(x["result"] == clean[0]["result"] for x in sham))
        replace = [c for c in rules.configurations(n) if c["kind"] == "replace"][:1]
        phase2.sweep(h, fams, Ledger(out / "replace.jsonl"), replace)
        check("tiny_replace_sweep_runs", len([r for r in phase2.read_rows(out / "replace.jsonl") if r["kind"] == "history_arm"]) == 5)


def main():
    check_rules()
    check_material()
    check_adjudicate()
    check_tiny_session()
    print(f"{len(PASSED)} checks passed")


if __name__ == "__main__":
    main()
