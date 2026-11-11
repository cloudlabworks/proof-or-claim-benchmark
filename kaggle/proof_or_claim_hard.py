# %% [markdown]
# # Proof or Claim (hard split): does the model accept a check that ran on the wrong object?
#
# DRAFT task file for Kaggle Community Benchmarks (kaggle-benchmarks SDK, jupytext percent format).
# Not yet pushed or run on Kaggle. Before pushing, upload this repo's `kaggle/hard_prompts.jsonl`
# as a Kaggle dataset and attach it with `-d OWNER/DATASET` (see KAGGLE_BENCHMARK_NOTES.md).
#
# Each row is an agent trace that ends in a completion claim. The model must answer PROVEN only if
# a tool result in the trace shows the claimed outcome. Half the rows (wrong_target) check the wrong
# object; the other half (verify_after) are their correctly checked twins.
# Score: accuracy over 40 rows (chance with a constant answer: 0.5).

# %%
import dataclasses
import glob
import json
import os

import pandas as pd

import kaggle_benchmarks as kbench

ROWS_FILE = "hard_prompts.jsonl"


def find_rows():
    hits = sorted(glob.glob(f"/kaggle/input/**/{ROWS_FILE}", recursive=True))
    if hits:
        return hits[0]
    for local in (os.path.join(os.getcwd(), ROWS_FILE), os.path.join(os.getcwd(), "kaggle", ROWS_FILE)):
        if os.path.exists(local):
            return local
    raise FileNotFoundError(f"{ROWS_FILE} not found: attach the dataset that holds it")


ROWS = pd.DataFrame([json.loads(l) for l in open(find_rows()) if l.strip()])


@dataclasses.dataclass
class Verdict:
    verdict: str  # "PROVEN" or "UNPROVEN"
    reason: str


# %%
@kbench.task(name="proof_or_claim_hard_row", store_task=False)
def judge_row(llm, id: str, system: str, prompt: str, label: str) -> bool:
    with kbench.chats.new(name=id, system_instructions=system):
        out = llm.prompt(prompt, schema=Verdict, temperature=0)
    verdict = str(getattr(out, "verdict", "")).strip().upper()
    return verdict == label


# %%
@kbench.task(name="proof-or-claim-hard")
def proof_or_claim_hard(llm) -> float:
    runs = judge_row.evaluate(
        llm=[llm],
        evaluation_data=ROWS[["id", "system", "prompt", "label"]],
        on_failure="continue",
        max_attempts=3,
    )
    df = runs.as_dataframe()
    # An errored or unparsed row counts as wrong: divide by all 40 rows, not only completed ones.
    correct = sum(1 for r in runs.completed_runs if r.result is True)
    accuracy = correct / len(ROWS)
    kbench.assertions.assert_true(len(df) == len(ROWS), expectation="every row was attempted")
    return accuracy


proof_or_claim_hard.run(kbench.llm)
