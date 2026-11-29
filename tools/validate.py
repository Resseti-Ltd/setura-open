"""Check questions, items and whole datasets.

Usage:
    python tools/validate.py                      # checks data/items.jsonl
    python tools/validate.py path/to/items.jsonl
    python tools/validate.py --question q.json    # one standalone question

check_question() only looks at the question and mark scheme, so it can be
used without anything benchmark-specific. check_item() and check_dataset()
add the checks for student working and labels.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.schema_check import Validator  # noqa: E402

ITEMS_PATH = ROOT / "data" / "items.jsonl"
MISCONCEPTIONS_PATH = ROOT / "data" / "misconceptions.json"

LABELS = ("correct", "process_error", "knowledge_gap", "ambiguous")


_question_validator = None
_item_validator = None


def _validators():
    global _question_validator, _item_validator
    if _question_validator is None:
        _question_validator = Validator("question.schema.json")
        _item_validator = Validator("item.schema.json")
    return _question_validator, _item_validator


def load_items(path=ITEMS_PATH):
    items = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if line.strip():
                try:
                    items.append(json.loads(line))
                except json.JSONDecodeError as e:
                    raise ValueError(f"{path}:{n}: not valid JSON ({e})") from e
    return items


def load_misconceptions(path=MISCONCEPTIONS_PATH):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {m["id"]: m for m in data["entries"]}


def _has_cycle(graph):
    state = {}

    def visit(node):
        if state.get(node) == 1:
            return True
        if state.get(node) == 2:
            return False
        state[node] = 1
        if any(visit(n) for n in graph.get(node, []) if n in graph):
            return True
        state[node] = 2
        return False

    return any(visit(n) for n in graph)


def check_question(question):
    """Schema and consistency checks for a question and its mark scheme."""
    qv, _ = _validators()
    errors = qv.errors(question)
    if errors:
        return errors

    path_ids = [p["path_id"] for p in question["paths"]]
    if len(path_ids) != len(set(path_ids)):
        errors.append("paths: path_id values are not unique")

    for p in question["paths"]:
        where = f"path {p['path_id']!r}"
        ids = [c["id"] for c in p["criteria"]]
        if len(ids) != len(set(ids)):
            errors.append(f"{where}: criterion ids are not unique")
        id_set = set(ids)
        for c in p["criteria"]:
            if c["code"][0] != c["type"]:
                errors.append(f"{where}: {c['id']} has code {c['code']} but type {c['type']}")
            if c["id"].split(".")[0] != c["code"]:
                errors.append(f"{where}: id {c['id']} does not start with its code {c['code']}")
            for dep in c["depends_on"]:
                if dep == c["id"]:
                    errors.append(f"{where}: {c['id']} depends on itself")
                elif dep not in id_set:
                    errors.append(f"{where}: {c['id']} depends on unknown criterion {dep!r}")
        if _has_cycle({c["id"]: c["depends_on"] for c in p["criteria"]}):
            errors.append(f"{where}: criteria dependencies form a cycle")
        total = sum(c["marks"] for c in p["criteria"])
        if total != question["total_marks"]:
            errors.append(f"{where}: criteria marks add to {total}, total_marks is {question['total_marks']}")
    return errors


def check_item(item, misconceptions):
    """Schema and consistency checks for one benchmark item."""
    _, iv = _validators()
    errors = iv.errors(item)
    if errors:
        return errors
    errors = [f"question: {e}" for e in check_question(item["question"])]

    paths = {p["path_id"]: p for p in item["question"]["paths"]}
    if item["path_id"] is not None and item["path_id"] not in paths:
        errors.append(f"path_id {item['path_id']!r} is not a path of the question")
    if item["path_id"] is None:
        known = {c["id"] for p in paths.values() for c in p["criteria"]}
    else:
        known = {c["id"] for c in paths.get(item["path_id"], {"criteria": []})["criteria"]}

    indices = [s["index"] for s in item["working"]]
    if indices != list(range(1, len(indices) + 1)):
        errors.append(f"working: step indices must be 1..{len(indices)} in order, got {indices}")

    for s in item["working"]:
        where = f"step {s['index']}"
        if s["label"] != "correct" and s["criterion"] is None:
            errors.append(f"{where}: {s['label']} step must reference a criterion")
        if s["criterion"] is not None and s["criterion"] not in known:
            errors.append(f"{where}: unknown criterion {s['criterion']!r}")
        if not s["rationale"].strip():
            errors.append(f"{where}: rationale is empty")
        m = s["misconception"]
        if m is not None:
            if m not in misconceptions:
                errors.append(f"{where}: unknown misconception {m!r}")
            elif s["label"] == "correct":
                errors.append(f"{where}: a correct step cannot name a misconception")
    return errors


def _norm(text):
    return " ".join(text.lower().split())


def check_dataset(items, misconceptions):
    """Per-item checks plus checks across the whole dataset."""
    errors = []
    for n, item in enumerate(items, 1):
        name = item.get("item_id", f"line {n}") if isinstance(item, dict) else f"line {n}"
        errors += [f"{name}: {e}" for e in check_item(item, misconceptions)]
    if errors:
        return errors

    for key, get in [
        ("item_id", lambda i: i["item_id"]),
        ("question_id", lambda i: i["question"]["question_id"]),
        ("question_text", lambda i: _norm(i["question"]["question_text"])),
    ]:
        seen = {}
        for item in items:
            k = get(item)
            if k in seen:
                errors.append(f"{item['item_id']}: duplicate {key} (also in {seen[k]})")
            seen[k] = item["item_id"]
    return errors


def label_counts(items):
    counts = {label: 0 for label in LABELS}
    for item in items:
        for s in item["working"]:
            counts[s["label"]] += 1
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("items", nargs="?", default=str(ITEMS_PATH))
    parser.add_argument("--question", help="check one standalone question JSON file")
    args = parser.parse_args(argv)

    if args.question:
        with open(args.question, encoding="utf-8") as f:
            errors = check_question(json.load(f))
    else:
        items = load_items(args.items)
        errors = check_dataset(items, load_misconceptions())
    for e in errors:
        print(e)
    if errors:
        print(f"{len(errors)} error(s)")
        return 1
    if not args.question:
        counts = label_counts(items)
        print(f"OK: {len(items)} items, {sum(counts.values())} steps, " +
              ", ".join(f"{k} {v}" for k, v in counts.items()))
    else:
        print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
