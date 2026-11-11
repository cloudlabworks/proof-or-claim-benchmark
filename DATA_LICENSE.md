# Data license

The data in this repository is licensed under the
**Creative Commons Attribution 4.0 International License (CC BY 4.0)**:
https://creativecommons.org/licenses/by/4.0/

This covers:

- `data/` (items, pairs, the consistency subset and the sandbox states)
- `splits/` (the hard split and its manifest)
- `baselines/` (recorded model and detector verdicts, and the result tables)
- `kaggle/hard_prompts.jsonl` (the hard split rendered as prompts)

The code (`scripts/`, `tools/`, `kaggle/*.py`) is under the MIT License in `LICENSE`.

Attribution: "Proof or Claim benchmark", with a link to this repository.

Provenance: the 41 Failure Lab items are runs of the MCP Failure Lab reference client, and the 16
Clinic items are cases and traces from Agent Trace Clinic. Both projects are MIT-licensed open source
from the same authors as this benchmark.

The baseline verdicts include short text replies from the open-weight models named in
`baselines/RESULTS.md`. Those replies are model outputs on synthetic inputs and are shared for
reproducibility; check each model's own license if you reuse them beyond that.
