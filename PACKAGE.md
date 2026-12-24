# Proof or Claim scorer

Score existing model predictions against labeled JSONL examples offline. The scorer does not call a model, execute trace contents, or bundle benchmark items or answers.

    proof-or-claim --items items.jsonl --pred predictions.jsonl --bootstrap 0 --json score.json

The [source repository](https://github.com/cloudlabworks/proof-or-claim-benchmark) documents the input format and sample data. Use your own licensed labels and predictions.
