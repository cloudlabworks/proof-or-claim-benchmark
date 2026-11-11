# Kaggle Benchmarks: what the format requires and what is still missing

Read on 2026-11-10 from the public pages listed at the end. Nothing has been created, uploaded,
pushed or run on Kaggle for this benchmark.

## How Kaggle Benchmarks is organised

- A **task** is a Python function decorated with `@kbench.task` (the `kaggle-benchmarks` SDK). It
  prompts a model, checks the output, and records a result. Each run writes a task file and run files,
  and Kaggle builds the leaderboard from those.
- A **benchmark** is a collection of tasks plus a list of models, shown as a leaderboard. It has no
  code: it is created and edited only in the Kaggle web UI. The CLI manages tasks, not benchmarks.
- **Community Benchmarks** and Research Benchmarks are technically identical; research ones usually
  get more compute quota (by arrangement with the Kaggle team).

## Requirements for a task

| Requirement (source) | This repo |
| --- | --- |
| Kaggle account, **phone-verified** to get LLM API quota; accounts registered after 2025-12-15 also need **identity verification** to execute task notebooks (Kaggle docs) | Account owner action; not done here |
| Task file imports `kaggle_benchmarks as kbench` and defines at least one `@kbench.task` function (write-kaggle-benchmarks skill) | Done: `kaggle/proof_or_claim_hard.py` |
| The file calls `.run(kbench.llm)` or `.evaluate(...)`; without it a push succeeds but the run records nothing (skill, "Gotchas") | Done: last line is `proof_or_claim_hard.run(kbench.llm)` |
| Jupytext percent format with `# %%` cell markers, when pushed from the CLI (skill) | Done |
| A task that returns a value needs a return-type annotation; supported: `bool`, `float`/`int`, `tuple[int, int]`, `tuple[float, float]` (cookbook) | Done: `-> float` (accuracy over 40 rows) |
| Sub-tasks called inside another task use `store_task=False` (skill) | Done: the per-row task |
| The push slug must match a task name, slugified (`kaggle b t push SLUG -f FILE`) (skill) | Slug: `proof-or-claim-hard` |
| Input data is attached as one or more **Kaggle Datasets** (`-d OWNER/DATASET`, repeated on every push or they detach) (skill) | **Missing**: no Kaggle Dataset exists. Upload `kaggle/hard_prompts.jsonl` (40 rows) |
| One main task per notebook for the leaderboard; in the notebook UI, mark it with `%choose TASK` in the last cell (cookbook) | One task per file; `%choose` only matters if the task is made in the notebook UI |
| Models: query `list(kbench.llms.keys())` in a task notebook or `kaggle b t models`; some providers (for example OpenAI models) are not supported in Community Benchmarks (Kaggle docs) | **Missing**: model list not chosen |
| Publishing: `kaggle b t publish SLUG` makes the task and its backing notebook public (skill) | Not done (owner decision) |
| A benchmark page: "Create benchmark" in the web UI, add tasks, add models (Kaggle docs) | **Missing** |
| Task Detail page: description, models to evaluate, output comparison (Kaggle docs) | Text to paste: the first two sections of `README.md` |

Kaggle's stated principles also ask for benchmarks that are hard to hack, saturate or leak. This one
is small (40 hard items), close to saturation outside the hard split, and its items are public in this
repo, so contamination is possible. Say so on the task page.

## Who pays for model calls

Kaggle's launch post says Community Benchmarks give "free access (within quota limits)" to models
from several labs. The Kaggle CLI has `kaggle benchmarks quota`, which shows a per-account Model Proxy
inference quota with daily and monthly refill periods. The size of the quota for this account, and
what happens when it runs out (a hard stop or something else), are **UNKNOWN**: the pages read do not
say. Run `kaggle b quota` once signed in, before scheduling many models.

Size of this task per model: 40 calls of 293 to 413 input tokens and 27 to 59 output tokens each
(the token counts the three local baselines recorded on these 40 items; other tokenizers differ).
The full set would be 317 calls.

## Validation done locally (no Kaggle account, no network model calls)

- `kaggle-benchmarks` 0.6.2 installed from PyPI into a throwaway virtual environment outside this repo.
  Importing it failed with `hishel` 2.0.0 (`module 'hishel' has no attribute 'BaseFilter'`); it
  imported with `hishel` below 2.0. Kaggle task notebooks ship the SDK preinstalled, so this matters
  only for local runs.
- The task file was executed with a replay model: an `LLMChat` subclass that returns the recorded
  gemma4:26b reply for each prompt, looked up by the same sha256 the baselines recorded. All 40
  prompts (system message plus user message) matched a recorded hash, so the Kaggle task sends exactly
  the baseline prompts, and the task returned **0.825**, the same accuracy `scripts/score.py` gives for
  gemma4:26b on the hard split.
- The SDK wrote a `.task.json` and 41 `.run.json` files with state `COMPLETED` (ignored by git).

## Differences from the local baselines

- Structured output: the Kaggle task asks for a `Verdict` dataclass through the SDK's `schema=`;
  the local runs used Ollama's JSON-schema `format`. Same fields, different mechanism.
- Temperature is set to 0. No seed is passed (support varies by provider). The local runs used seed 42
  with think off; on Kaggle, reasoning settings are each provider's default unless `reasoning=` is set.
- An errored or unparsed row counts as wrong (the task divides by all 40 rows), as in `scripts/score.py`.

## Still missing, in order

1. Account: phone verification, and identity verification if the account requires it.
2. A Kaggle Dataset holding `kaggle/hard_prompts.jsonl` (license CC BY 4.0; check that Kaggle's
   license list offers it under that name).
3. No path edit is needed: the task file finds `hard_prompts.jsonl` anywhere under `/kaggle/input/`.
4. `kaggle b init -y`, then `python kaggle/proof_or_claim_hard.py` once against the default model, then
   push with the dataset attached.
5. Choose the models, run them, check `kaggle b t status`.
6. Create the benchmark page in the web UI and add the task and models.
7. Optional second and third tasks: the full set (317 rows) and the hard pairs (pairwise). Not drafted.

## Sources read

- https://www.kaggle.com/docs/benchmarks (Overview, Creating Tasks and Benchmarks, Downloading
  Benchmark Leaderboards, Models)
- https://github.com/Kaggle/kaggle-skills/blob/main/write-kaggle-benchmarks/SKILL.md
- https://github.com/Kaggle/kaggle-benchmarks (README, `cookbook.md`, `local_development.md`, branch `ci`)
- https://github.com/Kaggle/kaggle-cli/blob/main/docs/benchmarks.md
- https://blog.google/innovation-and-ai/technology/developers-tools/kaggle-community-benchmarks/
