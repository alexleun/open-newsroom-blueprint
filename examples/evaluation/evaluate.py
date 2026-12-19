#!/usr/bin/env python3
"""Score category predictions against ground truth in a labels CSV (stdlib only).

Ground truth = label_final if filled, otherwise label_proposed.
Columns used: id, title, rules_category, label_proposed, proposed_by,
label_final, note. Compare rules vs the proposer column on the same set.
"""
import argparse
import csv
from collections import Counter, defaultdict


def agreement(rows, column, truth_key):
    correct = sum(1 for row in rows if row[column] == row[truth_key])
    return correct, correct / len(rows) * 100 if rows else 0.0


def recall_by_class(rows, column, truth_key):
    total, hit = Counter(), Counter()
    for row in rows:
        cls = row[truth_key]
        total[cls] += 1
        if row[column] == cls:
            hit[cls] += 1
    return {cls: (hit[cls], total[cls], 100 * hit[cls] / total[cls]) for cls in sorted(total)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    args = parser.parse_args()
    with open(args.csv_file, newline="", encoding="utf-8-sig") as handle:
        rows = [row for row in csv.DictReader(handle) if row.get("id")]
    if not rows:
        raise SystemExit("No rows found")
    for row in rows:
        row["truth"] = (row.get("label_final") or "").strip() or (row.get("label_proposed") or "").strip()
        row["rules_category"] = (row.get("rules_category") or "").strip()
        row["label_proposed"] = (row.get("label_proposed") or "").strip()
        row["label_final"] = (row.get("label_final") or "").strip()
    reviewed = sum(1 for row in rows if row["label_final"])
    print(f"Rows: {len(rows)} | editor corrections in label_final: {reviewed}")
    print("Ground truth distribution:", dict(sorted(Counter(row["truth"] for row in rows).items())))
    for column in ("rules_category", "label_proposed"):
        correct, pct = agreement(rows, column, "truth")
        print(f"{column:<15} agreement: {correct}/{len(rows)} ({pct:.1f}%)")
    print("\nPer-class recall (rules | proposed | support):")
    rules_recall = recall_by_class(rows, "rules_category", "truth")
    proposed_recall = recall_by_class(rows, "label_proposed", "truth")
    for cls in sorted(rules_recall):
        r_hit, total, r_pct = rules_recall[cls]
        p_hit, _, p_pct = proposed_recall.get(cls, (0, total, 0.0))
        print(f"  {cls:<14} rules {r_pct:5.1f}% | proposed {p_pct:5.1f}% | support {total}")
    print("\nRules confusions (predicted -> truth):")
    confusions = Counter((row["rules_category"], row["truth"]) for row in rows if row["rules_category"] != row["truth"])
    for (predicted, truth), count in confusions.most_common():
        print(f"  {predicted} -> {truth}: {count}")
    print("\nProposed confusions (predicted -> truth):")
    confusions = Counter((row["label_proposed"], row["truth"]) for row in rows if row["label_proposed"] != row["truth"])
    for (predicted, truth), count in confusions.most_common():
        print(f"  {predicted} -> {truth}: {count}")


if __name__ == "__main__":
    main()
