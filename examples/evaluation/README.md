# Sample evaluation dataset (synthetic)

This folder demonstrates how to structure and score the **classification evaluation gate** described in [`docs/06-category-classification.md`](../../docs/06-category-classification.md) and [`reference-case-study/classification-evaluation.md`](../../reference-case-study/classification-evaluation.md).

## Files

| File | Purpose |
| --- | --- |
| `labels.sample.csv` | 20 **synthetic** articles covering category boundary cases. Clearly not real news; safe to copy and replace with real feed samples from your sources. |
| `evaluate.py` | Stdlib-only scorer: ground truth = `label_final` if filled else `label_proposed`; prints agreement, per-class recall/support, and confusion pairs for `rules_category` and `label_proposed`. |

## Run it

```bash
cd examples/evaluation
python3 evaluate.py labels.sample.csv
```

In this synthetic example:

- rules agree with ground truth on 13/20 rows (65.0%);
- the proposer (`label_proposed`) agrees on 18/20 (90.0%);
- 2 rows were editor-corrected in `label_final` (`s03` product launch = technology not science; `s13` variety-show appearance = entertainment not regional);
- the boundary notes explain the expected rule for each row.

## Columns

`id, source, language, title, summary, rules_category, label_proposed, proposed_by, label_final, note`

- `rules_category` — prediction of the deterministic keyword classifier.
- `label_proposed` — label proposed by a model **different** from the decision model under test; record `proposed_by`.
- `label_final` — blank when the editor accepts the proposal; filled with the correct category when the editor disagrees.
- `ground truth` — `label_final` if non-blank, otherwise `label_proposed`.
- `note` — why the row exists, especially boundary scenarios.

## How this maps to the real gate

The real gate needs **at least 150 real articles** from enabled feeds, including scenario rows like these; a proposer model different from the tested model; editor review of every rule-vs-proposal disagreement plus a random sample of at least 50 agreements; and a recorded decision that AI agreement is ≥85% and higher than rules, plus a confidence threshold sweep, confusion matrix, token use, latency, failures, and limitations.

`labels.sample.csv` is tiny and synthetic — it is for orientation only, not acceptable evidence to enable a model. Expected categories are English slugs from [`templates/category-criteria.example.json`](../../templates/category-criteria.example.json); adapt slugs/languages/criteria to your edition.
