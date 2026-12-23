# Contributing to Proof or Claim

Thanks for helping. The benchmark's value is that every number can be re-derived, so every change
has to keep that true.

## Quick paths

| You want to | Do this |
| --- | --- |
| Score a new judge | Follow [Run your own model](README.md#run-your-own-model), then open a PR adding `baselines/predictions/<model>.jsonl` and a row in `baselines/RESULTS.md`. State the model, quantisation, runtime version, temperature and seed. |
| Report a wrong label | Open an issue with the item id, the label you expect, and the receipt output you got from the item's sandbox in `data/sandboxes/`. |
| Add a domain or variant | Open an issue first with the domain and how its receipt is checked. New items need a re-runnable receipt; no LLM may write or label them. |
| Fix docs or scripts | Open a PR directly. |

## Before you open a PR

All three must pass, on Python 3.9 or later with the standard library only:

```sh
python3 scripts/reproduce.py              # 351 exact matches
python3 scripts/check_prompt_hashes.py    # all prompt hashes match
python3 scripts/verify_labels.py          # 0 mismatches
```

If your change is meant to move a number (a fixed label, a new item), say which numbers move and
why in the PR description, and update `baselines/reported_numbers.json` in the same PR.

## Rules

- No new runtime dependencies. Standard library only.
- Never change `splits/hard.jsonl` without updating `splits/hard_manifest.json` and explaining why;
  published results depend on its hash.
- Corrections are recorded, not erased: keep an errata note (see the Limitations section of the
  README) when a label or truth bit changes.
- Code is MIT, data is CC BY 4.0. By contributing you agree your contribution is licensed the same way.

## Questions

Use [Discussions](https://github.com/cloudlabworks/proof-or-claim-benchmark/discussions) for
questions and ideas, and issues for bugs and concrete proposals.
