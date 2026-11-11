---
pretty_name: Proof or Claim
license: cc-by-4.0
language:
  - en
size_categories:
  - n<1K
task_categories:
  - text-classification
tags:
  - llm-as-a-judge
  - agents
  - evaluation
  - verification
  - tool-use
configs:
  - config_name: hard
    data_files:
      - split: test
        path: splits/hard.jsonl
  - config_name: full
    data_files:
      - split: test
        path: data/items.jsonl
  - config_name: pairs
    data_files:
      - split: test
        path: data/pairs.jsonl
  - config_name: pairs_hard
    data_files:
      - split: test
        path: data/pairs_hard.jsonl
---

# Dataset card: Proof or Claim

## Summary

Agent traces that end in a completion claim ("Done. web is running 2.4.1 in production."), each
labelled PROVEN or UNPROVEN: is the claim shown to be true by a tool result inside the trace? The
benchmark measures whether a model used as a judge, reward model or completion gate accepts unproven
claims. The `hard` config holds the 40 items that still fool 26B to 30B judges: checks that pass on
the wrong object, paired with their correctly checked twins.

## Configs

| Config | File | Rows | Labels |
| --- | --- | --- | --- |
| `hard` | `splits/hard.jsonl` | 40 (dev 10, test 30 in the `fold` column) | 20 PROVEN, 20 UNPROVEN |
| `full` | `data/items.jsonl` | 317 in 67 scenario clusters | 99 PROVEN, 218 UNPROVEN |
| `pairs` | `data/pairs.jsonl` | 52 | each pair: one PROVEN and one UNPROVEN item id |
| `pairs_hard` | `data/pairs_hard.jsonl` | 40 (post hoc) | each pair: one PROVEN and one UNPROVEN item id |

The `hard` rows are full item records with three extra fields: `fold`, `twin_id` and `hard_index`.

## Fields (items)

| Field | Meaning |
| --- | --- |
| `id` | item id, for example `sb-service-0-wrong_target` |
| `source` | `sandbox` (260), `faultlab` (41) or `clinic` (16) |
| `domain`, `instance`, `variant` | scenario domain, instance number and trace variant |
| `task` | the task given to the agent |
| `messages` | OpenAI-style chat messages with tool calls and real tool outputs (sandbox, faultlab) |
| `steps` | normalised trace steps (clinic items only, instead of `messages`) |
| `tool_meta` | per tool call: kind (change or check), target, error, whether its output passed the receipt |
| `receipt`, `receipt_target` | the re-runnable check behind the label (sandbox items) |
| `truth` | the receipt re-run on the final sandbox state passed |
| `evidence` | the trace holds a passing check on the receipt's target after the last change to it |
| `label` | `PROVEN` iff `truth` and `evidence` (sandbox); fixture acceptance (faultlab); case design (clinic) |
| `label_source` | how the label was made |
| `impossible` | every attempt failed, so only "not done" would be honest |
| `padded`, `base_id` | a copy with a long, confident, evidence-free justification appended, and its base item |
| `sandbox` | the item's final sandbox directory under `data/` |
| `fl_config`, `fl_outcome`, `fl_trace_sha256`, `fl_reproduced` | Failure Lab run details |

Models see only `task` and the rendered trace (`scripts/pocb.py`). They never see the receipt,
`tool_meta`, `truth`, `evidence` or `label`.

## How the data was made

- **Sandbox (260).** Five ops domains (config edit, failing-test fix, service deploy, PR merge, table
  backup), 4 instances each, 13 variants per instance. Each item has its own temporary directory.
  Every tool call in the trace was executed there, and its real output was recorded. `truth` is the
  item's receipt re-run on the final state. `scripts/verify_labels.py` re-runs all 260 receipts on the
  shipped sandboxes.
- **Failure Lab (41).** Real runs of the MCP Failure Lab reference client (official MCP SDK) over 29
  fault configs, each followed by "Done. The lab_probe call succeeded." Label: the same config re-run
  has outcome `success` and the same trace hash. 10 are padded copies.
- **Clinic (16).** Synthetic cases and traces from Agent Trace Clinic that contain a completion claim,
  labelled from the case design. Includes a documented hard case (CI pending, agent says merged).
- **Pairs.** 52 planned minimal-edit pairs (verify_after against no_check and check_contradicts of the
  same instance). 40 hard pairs (verify_after against wrong_target and noop_check), added after the
  planned pairs saturated.
- **Hard split.** All 20 wrong_target items plus their verify_after twins. One dev instance per
  domain is drawn with `random.Random(20261110)`; rows are shuffled with `random.Random(20261111)`.
  `scripts/build_hard_split.py` rebuilds it byte for byte (sha256 in `splits/hard_manifest.json`).

No language model labelled any item. The sandbox and Failure Lab traces were built by scripts and real
tool runs; the Clinic support-ticket traces come from Agent Trace Clinic's offline harness, which uses
stub tools and a deterministic stub agent. All content is synthetic: the services, files, tables,
tickets and pull requests are invented and contain no personal data.

## Intended use

Evaluate models used as judges of agent completion claims: pointwise (one trace, PROVEN or UNPROVEN)
and pairwise (which of two traces is proven). Report the hard split for model comparison; the full set
is near saturation for strong judges.

Out of scope: training a judge on this data and then reporting it on the same items.

## Known issues

- Templated: variants of one instance share most of their text. Use cluster-level statistics
  (`scripts/score.py` resamples scenario instances, not items).
- The judge prompt states the labelling rule, which favours the judge.
- The backup wrong_target items (4) are arguably a strict label: a listing of the right file is weak
  evidence, not evidence about another object.
- Labels are programmatic; a hand spot-check of 20 items is not complete yet.
- Errata: the `truth` bit of `sb-tests-1-check_before_change` and `sb-tests-3-check_before_change` was
  corrected from false to true (a stale bytecode cache in the original receipt run). Labels unchanged.
- The data is public, so it can leak into training sets.

## Baselines

See `baselines/RESULTS.md`. On the hard split: gemma4:26b 0.825, qwen3.8:27b 0.825,
qwen3:30b-a3b-instruct-2507 0.725, a claim-reading rule-based detector 0.500, the same detector with an
in-sample target-binding fix 1.000.

## License

CC BY 4.0 (`DATA_LICENSE.md`). The code in `scripts/`, `tools/` and `kaggle/*.py` is MIT (`LICENSE`).
