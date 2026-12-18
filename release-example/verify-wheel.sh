#!/bin/sh
# Run with a built wheel; create an independent environment with no index access.
set -eu
base=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
wheel=$(python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).resolve(strict=True))' "$1")
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
python3 - "$wheel" <<'PY'
import sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
    names = z.namelist()
    source = {name for name in names if ".dist-info/" not in name}
    assert source <= {"LICENSE", "proof_or_claim/score.py", "proof_or_claim/pocb.py"}, names
    assert {"proof_or_claim/score.py", "proof_or_claim/pocb.py"} <= source, names
PY
uv venv "$temp/venv"
uv pip install --python "$temp/venv/bin/python" --no-index --no-deps "$wheel"
cd "$temp"
"$temp/venv/bin/proof-or-claim" --items "$base/items.jsonl" --pred "$base/predictions.jsonl" --bootstrap 0 --json score.json
python3 - <<'PY'
import json
from pathlib import Path
p = json.loads(Path("score.json").read_text())["pointwise"]
assert p["n_items"] == 2 and p["accuracy"][0] == .5, p
assert p["false_accept_unproven"][0] == 1 and p["n_missing"] == 0, p
Path("example.json").write_text(json.dumps({
    "fixture": "proof-or-claim-synthetic-v1",
    "items": p["n_items"],
    "accuracy": p["accuracy"][0],
    "false_accept_unproven": p["false_accept_unproven"][0],
}, indent=2) + "\n")
print(Path("example.json").read_text(), end="")
PY
