#!/usr/bin/env python3
"""Consolidate blind rater files into model/assessment.json (schema 2). Stdlib only.

Usage: consolidate_assessment.py [--raters DIR] [--check] [--out FILE]
Inputs: model/raters/R*.json (rubric: model/RUBRIC.md) and model/assessment_context.json.
--check regenerates in memory and exits 1 if the committed file differs.
"""
import argparse, itertools, json, math, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGES = {  # rater label -> (id, mandatory)
    "intent and specification": ("intent-spec", True), "planning": ("planning", True),
    "generation": ("generation", True), "verification": ("verification", True),
    "merge": ("merge", True), "release and deployment": ("release-deploy", True),
    "learning and evolution": ("learning-evolution", False)}
GRADE_RANK = {"E0": 0, "E1": 1, "E2": 2, "E3": 3}
CONF = {0: "low", 1: "low", 2: "medium", 3: "high"}
FAMILY = {"R1": "sonnet", "R2": "opus", "R3": "sonnet"}  # rater model families (informational)


def r3(x): return round(x + 0.0, 3)


def median(v):
    return statistics.median(v)


def alpha_interval(units):
    """Krippendorff's alpha, interval metric, no missing values. units: list of value lists."""
    units = [u for u in units if len(u) > 1]
    n = sum(len(u) for u in units)
    do = sum(sum((a - b) ** 2 for a, b in itertools.permutations(u, 2)) / (len(u) - 1) for u in units) / n
    allv = [x for u in units for x in u]
    de = sum((a - b) ** 2 for a, b in itertools.permutations(allv, 2)) / (n * (n - 1))
    return None if de == 0 else r3(1 - do / de)


def confidence(evidence_lists):
    """Highest grade g such that a majority of raters cite best evidence >= g."""
    best = [max((GRADE_RANK[e["grade"]] for e in ev), default=0) for ev in evidence_lists]
    need = len(best) // 2 + 1
    for g in (3, 2, 1, 0):
        if sum(b >= g for b in best) >= need:
            return CONF[g]
    return "low"


def merge(lists, cap):
    out, seen = [], set()
    for tier in itertools.zip_longest(*lists):
        for s in tier:
            if s and s not in seen:
                seen.add(s); out.append(s)
    return out[:cap]


def build(raters_dir, ctx_path):
    ctx = json.loads(Path(ctx_path).read_text())
    model = json.loads((ROOT / "model/components.json").read_text())
    raters = [json.loads(p.read_text()) for p in sorted(Path(raters_dir).glob("R*.json"))]
    ids = [r["rater"] for r in raters]
    if len(raters) < 3:
        sys.exit("error: need at least three raters")
    stages, st_units = [], []
    for label, (sid, mand) in STAGES.items():
        per = {r["rater"]: next(s for s in r["stages"] if s["stage"] == label) for r in raters}
        lv = {k: v["level"] for k, v in per.items()}
        vals = list(lv.values())
        stages.append({
            "stage": sid, "label": label, "mandatory": mand, "level": int(median(vals)),
            "raters": lv, "all_agree": len(set(vals)) == 1, "spread": max(vals) - min(vals),
            "confidence": confidence([v["evidence"] for v in per.values()]),
            "evidence": merge([[e["claim"] for e in v["evidence"]] for v in per.values()], 5)})
        st_units.append(vals)
    mand = [s for s in stages if s["mandatory"]]
    op = min(s["level"] for s in mand)
    limiting = [s["stage"] for s in mand if s["level"] == op]

    profile, gr_units, pair_diffs = [], [], []
    names = [g["id"] for g in model["groups"]]
    for gid in names:
        per = {r["rater"]: next(g for g in r["groups"] if g["group"] == gid) for r in raters}
        sc = {k: v["score"] for k, v in per.items()}
        vals = list(sc.values())
        pd = [abs(a - b) for a, b in itertools.combinations(vals, 2)]
        pair_diffs += pd
        gr_units.append(vals)
        gaps = merge([ctx["group_gaps"][gid][:2], *[v["next_level_missing"] for v in per.values()]], 5)
        profile.append({
            "group": gid, "score": round(median(vals), 1), "raters": sc,
            "min": min(vals), "max": max(vals), "spread": r3(max(vals) - min(vals)),
            "mean_abs_pairwise_diff": r3(sum(pd) / len(pd)),
            "confidence": confidence([v["evidence"] for v in per.values()]),
            "evidence": merge([[e["claim"] for e in v["evidence"]] for v in per.values()], 5),
            "gaps": gaps})

    adj = []
    for s in stages:
        if not s["all_agree"]:
            adj.append({"item": s["stage"], "kind": "stage", "reason": "raters disagree",
                        "values": s["raters"], "status": "pending"})
    for p in profile:
        if p["spread"] > 1.0:
            adj.append({"item": p["group"], "kind": "group", "reason": "spread above 1.0",
                        "values": p["raters"], "status": "pending"})
    decisions = {}
    adj_path = Path(__file__).resolve().parent.parent / "model" / "adjudication.json"
    adj_doc = json.loads(adj_path.read_text()) if adj_path.exists() else {"decisions": []}
    for d in adj_doc["decisions"]:
        decisions[(d["kind"], d["item"])] = d
    for a in adj:
        d = decisions.get((a["kind"], a["item"]))
        if d:
            a.update({"status": "adjudicated", "decision": d["decision"],
                      "decided_by": d["decided_by"], "date": d["date"]})
    n_pending = sum(a["status"] == "pending" for a in adj)
    if not adj:
        human = "none needed: no flagged disagreements"
    elif n_pending:
        human = f"pending: {n_pending} of {len(adj)} flagged items await a person; see adjudication"
    else:
        human = (f"all {len(adj)} flagged items adjudicated (model/adjudication.json)"
                 + ("" if adj_doc.get("independent") else "; adjudicator is not independent of the subject"))
    mean = round(sum(p["score"] for p in profile) / len(profile), 2)
    return {
        "schema_version": 2,
        "subject": ctx["subject"],
        "method": {
            "raters": [{"id": r["rater"], "method": r["method"], "model_family": FAMILY.get(r["rater"], "unspecified")}
                       for r in raters],
            "rubric": "model/RUBRIC.md",
            "consolidation": "median of blind raters; generated by scripts/consolidate_assessment.py",
            "agreement": {
                "stages": {"all_agree_share": r3(sum(s["all_agree"] for s in stages) / len(stages)),
                           "max_spread": max(s["spread"] for s in stages),
                           "krippendorff_alpha_interval": alpha_interval(st_units)},
                "groups": {"mean_abs_pairwise_diff": r3(sum(pair_diffs) / len(pair_diffs)),
                           "max_spread": r3(max(p["spread"] for p in profile)),
                           "krippendorff_alpha_interval": alpha_interval(gr_units)}},
            "human_adjudication": human},
        "operational_autonomy": {"level": op, "limiting_stages": limiting,
                                 "rule": "minimum over mandatory stages"},
        "stages": stages,
        "maturity_profile": profile,
        "maturity_mean": {"value": mean, "note": "a maturity statistic, not an autonomy level"},
        "targets": {"horizon_target": ctx["horizon_target"], "per_group": ctx["targets"]},
        "cross_cutting": ctx["cross_cutting"],
        "blockers_to_next_level": ctx["blockers_to_next_level"],
        "adjudication": adj}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raters", default=str(ROOT / "model/raters"))
    ap.add_argument("--context", default=str(ROOT / "model/assessment_context.json"))
    ap.add_argument("--out", default=str(ROOT / "model/assessment.json"))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    text = json.dumps(build(a.raters, a.context), indent=2, ensure_ascii=False) + "\n"
    out = Path(a.out)
    if a.check:
        if not out.exists() or out.read_text() != text:
            print(f"DRIFT: {out.name} differs from rater consolidation; run scripts/consolidate_assessment.py")
            sys.exit(1)
        print("assessment consolidated from raters: in sync")
        return
    out.write_text(text)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
