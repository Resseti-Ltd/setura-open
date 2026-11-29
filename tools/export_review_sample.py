"""Export a random sample of items to CSV for a teacher to spot-check.

Usage:
    python tools/export_review_sample.py [--n 30] [--seed 2026] [--out review/sample.csv]

One row per step. The reviewer fills in the last three columns:
reviewer_agrees (yes / no), reviewer_label (if they disagree) and
reviewer_notes. The sample is the same every time for a given seed.
"""

import argparse
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.validate import load_items  # noqa: E402

COLUMNS = [
    "item_id", "tier", "topic", "question", "correct_answer", "mark_scheme",
    "step_index", "student_step", "label", "criterion", "misconception", "rationale",
    "reviewer_agrees", "reviewer_label", "reviewer_notes",
]


def mark_scheme_text(question, path_id):
    paths = question["paths"]
    if path_id is not None:
        paths = [p for p in paths if p["path_id"] == path_id] + [p for p in paths if p["path_id"] != path_id]
    parts = []
    for p in paths:
        crits = "; ".join(f"{c['id']}: {c['description']}" for c in p["criteria"])
        parts.append(f"[{p['label']}] {crits}" if len(paths) > 1 else crits)
    return " || ".join(parts)


def sample_rows(items, n, seed):
    chosen = sorted(random.Random(seed).sample(items, n), key=lambda i: i["item_id"])
    rows = []
    for item in chosen:
        q = item["question"]
        for s in item["working"]:
            rows.append({
                "item_id": item["item_id"],
                "tier": item["tier"],
                "topic": q["topic"],
                "question": q["question_text"],
                "correct_answer": q["answer"],
                "mark_scheme": mark_scheme_text(q, item["path_id"]),
                "step_index": s["index"],
                "student_step": s["text"],
                "label": s["label"],
                "criterion": s["criterion"] or "",
                "misconception": s["misconception"] or "",
                "rationale": s["rationale"],
                "reviewer_agrees": "",
                "reviewer_label": "",
                "reviewer_notes": "",
            })
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n", type=int, default=30)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--items", default=str(ROOT / "data" / "items.jsonl"))
    parser.add_argument("--out", default=str(ROOT / "review" / "sample.csv"))
    args = parser.parse_args(argv)

    rows = sample_rows(load_items(args.items), args.n, args.seed)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} steps from {args.n} items to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
