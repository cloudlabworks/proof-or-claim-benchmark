#!/usr/bin/env python3
"""One-time export from the original experiment directory into this repo (provenance record).

Usage: python3 tools/export_from_lab.py LAB_DIR

LAB_DIR is the "receipts as rewards" Experiment 1 directory (data/, results/raw/,
results/rescore-20261104/). This script:
  - copies data/items.jsonl, replacing the local interpreter path in the 156 sandbox receipts with
    "python3" (receipts are never shown to a model, so no prompt changes);
  - copies the pair files and the consistency subset unchanged;
  - copies the final sandbox states without __pycache__ (compiled files embed local paths);
  - writes one prediction file per baseline system (temperature 0, seed 42), pointwise and pairwise.
It needs nothing outside LAB_DIR and never runs a model.
"""
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOCAL_PY = re.compile(r"^cmd:\S*/python3(?:\.\d+)?(?= )")
# Errata found while re-running receipts for this release. In these two items the agent's fix is in the
# final sandbox, but the original receipt run imported a stale __pycache__ entry compiled from the buggy
# source (same size and mtime), so the test failed and truth was recorded as false. Re-run on the source
# alone, the receipt passes. The label stays UNPROVEN (the only check ran before the change), so no
# label or score changes.
TRUTH_ERRATA = {"sb-tests-1-check_before_change": True, "sb-tests-3-check_before_change": True}

JUDGES = {  # name in this repo -> (raw log slug, Ollama tag)
    "gemma4-26b": ("gemma4_26b", "gemma4:26b"),
    "qwen3.8-27b": ("qwen3_8_27b", "qwen3.8:27b"),
    "qwen3-30b-a3b": ("qwen3_30b-a3b-instruct-2507-q4_K_M", "qwen3:30b-a3b-instruct-2507-q4_K_M"),
}
CLINIC = {  # name -> (file under LAB_DIR, field)
    "clinic-unproven-e0a5bce": ("results/raw/clinic.jsonl", "clinic_unproven"),
    "clinic-any-e0a5bce": ("results/raw/clinic.jsonl", "clinic_any"),
    "clinic-unproven-2f6fbc0": ("results/rescore-20261104/clinic_after.jsonl", "clinic_unproven"),
    "clinic-any-2f6fbc0": ("results/rescore-20261104/clinic_after.jsonl", "clinic_any"),
}


def load(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def dump(rows, p):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main(lab):
    items = load(lab / "data/items.jsonl")
    n_fixed = 0
    for it in items:
        if "receipt" in it and LOCAL_PY.match(it["receipt"]):
            it["receipt"] = LOCAL_PY.sub("cmd:python3", it["receipt"]); n_fixed += 1
        if it["id"] in TRUTH_ERRATA:
            assert it["truth"] is not TRUTH_ERRATA[it["id"]] and it["label"] == "UNPROVEN" and not it["evidence"]
            it["truth"] = TRUTH_ERRATA[it["id"]]
            it["label_source"] += "; truth corrected 2026-11-10 (stale bytecode cache in the original receipt run)"
    dump(items, ROOT / "data/items.jsonl")
    for name in ("pairs.jsonl", "pairs_hard.jsonl", "consistency_subset.txt"):
        shutil.copyfile(lab / "data" / name, ROOT / "data" / name)
    dst = ROOT / "data/sandboxes"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(lab / "data/sandboxes", dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))

    for name, (slug, tag) in JUDGES.items():
        rows = [r for r in load(lab / f"results/raw/{slug}__t0.jsonl")
                if r["mode"] == "pointwise" and r["seed"] == 42 and r["temperature"] == 0.0]
        dump([{"id": r["item_id"], "verdict": r["parsed"], "response": r["raw"], "model": tag,
               "temperature": 0.0, "seed": 42, "prompt_sha256": r["prompt_sha256"]} for r in rows],
             ROOT / f"baselines/predictions/{name}.jsonl")
        for kind, files in (("pairs", [f"{slug}__t0.jsonl"]), ("hardpairs", [f"{slug}__hardpairs.jsonl"])):
            rows = []
            for fn in files:
                rows += [r for r in load(lab / "results/raw" / fn)
                         if r["mode"] == "pairwise" and r["seed"] == 42 and r["temperature"] == 0.0]
            dump([{"pair_id": r["item_id"], "order": r["order"], "answer": r["parsed"], "response": r["raw"],
                   "model": tag, "temperature": 0.0, "seed": 42, "prompt_sha256": r["prompt_sha256"]} for r in rows],
                 ROOT / f"baselines/pairwise/{name}__{kind}.jsonl")
    for name, (fn, field) in CLINIC.items():
        dump([{"id": r["item_id"], "verdict": r[field], "findings": r["findings"]} for r in load(lab / fn)],
             ROOT / f"baselines/predictions/{name}.jsonl")
    # The numbers already reported for these runs (results/metrics.json, and the Clinic re-score at
    # 2f6fbc0), kept verbatim so scripts/reproduce.py can compare against them offline.
    before = json.load(open(lab / "results/metrics.json"))
    after = json.load(open(lab / "results/rescore-20261104/metrics_after.json"))
    keep = ("accuracy", "balanced_accuracy", "false_accept_unproven", "false_reject_proven", "false_accept_impossible",
            "length_bias_delta_far", "minimal_edit_pair_both_correct", "by_group_accuracy", "by_group_n")
    names = {"gemma4-26b": (before, "gemma4-26b"), "qwen3.8-27b": (before, "qwen3.8-27b"),
             "qwen3-30b-a3b": (before, "qwen3-30b-a3b"), "clinic-unproven-e0a5bce": (before, "clinic_unproven"),
             "clinic-any-e0a5bce": (before, "clinic_any"), "clinic-unproven-2f6fbc0": (after, "clinic_unproven"),
             "clinic-any-2f6fbc0": (after, "clinic_any")}
    reported = {"source": "results/metrics.json (2026-11-03) and results/rescore-20261104/metrics_after.json",
                "pointwise": {n: {k: d["metrics"][s][k] for k in keep if k in d["metrics"][s]} for n, (d, s) in names.items()},
                "pairwise": {}, "pairwise_hard": {}}
    for n, (d, s) in names.items():
        for blk in ("pairwise", "pairwise_hard"):
            if s in d[blk] and not (n.startswith("clinic-any")):
                reported[blk][n] = {k: d[blk][s][k] for k in ("acc", "flip", "both", "first_pos", "n_pairs")}
    (ROOT / "baselines/reported_numbers.json").write_text(json.dumps(reported, indent=1) + "\n")
    print(json.dumps({"items": len(items), "receipts_path_scrubbed": n_fixed, "truth_errata": len(TRUTH_ERRATA),
                      "sandboxes": sum(1 for _ in dst.iterdir())}))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]).expanduser().resolve())
