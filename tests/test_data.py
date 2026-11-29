"""Label quality checks on data/items.jsonl."""

import json
import re
from collections import Counter
from pathlib import Path

import pytest

from tools.schema_check import Validator
from tools.validate import (LABELS, check_dataset, check_question, label_counts,
                            load_items, load_misconceptions)

ROOT = Path(__file__).resolve().parent.parent
ITEMS = load_items()
MISCONCEPTIONS = load_misconceptions()


def test_dataset_size():
    assert 150 <= len(ITEMS) <= 200


def _position(index, n):
    if n == 1:
        return "only"
    return "first" if index == 1 else ("last" if index == n else "middle")


@pytest.mark.parametrize("label", ["process_error", "knowledge_gap", "ambiguous"])
def test_error_steps_are_spread_across_positions(label):
    # No error label may cluster at the first, middle or last step.
    counts = Counter(_position(s["index"], len(i["working"])) for i in ITEMS
                     for s in i["working"] if s["label"] == label)
    placed = counts["first"] + counts["middle"] + counts["last"]
    for pos in ("first", "middle", "last"):
        assert 0.25 <= counts[pos] / placed <= 0.42, f"{label}: {dict(counts)}"
    assert counts["only"] <= 0.1 * placed


def test_higher_working_is_long_enough():
    higher = [len(i["working"]) for i in ITEMS if i["tier"] == "higher"]
    assert sum(higher) / len(higher) >= 3.8


@pytest.mark.parametrize("single, paired", [("item-0016", "item-0181"), ("item-0017", "item-0182")])
def test_paired_items_show_the_standard(single, paired):
    # The same misconception: ambiguous once, a knowledge gap when repeated.
    by_id = {i["item_id"]: i for i in ITEMS}
    one = [s for s in by_id[single]["working"] if s["label"] != "correct"]
    two = [s for s in by_id[paired]["working"] if s["label"] != "correct"]
    assert [s["label"] for s in one] == ["ambiguous"]
    assert [s["label"] for s in two] == ["knowledge_gap", "knowledge_gap"]
    assert {s["misconception"] for s in two} == {one[0]["misconception"]}


def test_every_item_is_valid_and_consistent():
    assert check_dataset(ITEMS, MISCONCEPTIONS) == []


@pytest.mark.parametrize("item", ITEMS, ids=[i["item_id"] for i in ITEMS])
def test_question_part_validates_on_its_own(item):
    assert Validator("question.schema.json").errors(item["question"]) == []
    assert check_question(item["question"]) == []


def test_every_error_step_references_a_criterion():
    missing = [(i["item_id"], s["index"]) for i in ITEMS for s in i["working"]
               if s["label"] != "correct" and not s["criterion"]]
    assert missing == []


def test_rationales_are_not_empty():
    empty = [(i["item_id"], s["index"]) for i in ITEMS for s in i["working"]
             if not s["rationale"].strip()]
    assert empty == []


def test_ambiguous_rationales_name_two_readings():
    # An ambiguous label must say what the two readings are (TAXONOMY.md).
    bad = [(i["item_id"], s["index"]) for i in ITEMS for s in i["working"]
           if s["label"] == "ambiguous" and " or " not in s["rationale"]]
    assert bad == []


def test_no_duplicate_items():
    for key in ("item_id",):
        assert len({i[key] for i in ITEMS}) == len(ITEMS)
    assert len({i["question"]["question_id"] for i in ITEMS}) == len(ITEMS)
    texts = [" ".join(i["question"]["question_text"].lower().split()) for i in ITEMS]
    assert [t for t, n in Counter(texts).items() if n > 1] == []
    workings = [json.dumps([s["text"] for s in i["working"]]) + i["question"]["question_text"] for i in ITEMS]
    assert len(set(workings)) == len(ITEMS)


def test_misconception_ids_are_unique():
    with open(ROOT / "data" / "misconceptions.json", encoding="utf-8") as f:
        ids = [m["id"] for m in json.load(f)["entries"]]
    assert len(ids) == len(set(ids))


def test_every_used_misconception_exists():
    used = {s["misconception"] for i in ITEMS for s in i["working"] if s["misconception"]}
    assert used - set(MISCONCEPTIONS) == set()


def _readme_block(name):
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    m = re.search(rf"<!-- {name}:start -->(.*?)<!-- {name}:end -->", text, re.S)
    assert m, f"README.md has no {name} block"
    return m.group(1)


def test_label_counts_match_readme():
    block = _readme_block("label-counts")
    stated = {}
    for label, count in re.findall(r"^\|\s*`?(\w+)`?\s*\|\s*(\d+)\s*\|", block, re.M):
        stated[label] = int(count)
    counts = label_counts(ITEMS)
    for label in LABELS:
        assert stated.get(label) == counts[label], f"README says {stated.get(label)} {label}, data has {counts[label]}"
    assert stated.get("total") == sum(counts.values())
    items_line = re.search(r"(\d+) items", block)
    assert items_line and int(items_line.group(1)) == len(ITEMS)


def test_no_em_dashes_in_repo_text():
    bad = []
    for path in ROOT.rglob("*"):
        if ".git" in path.parts or not path.is_file():
            continue
        if path.suffix in {".md", ".json", ".jsonl", ".py", ".yml", ".csv", ".txt"} or path.name == "LICENSE":
            if chr(0x2014) in path.read_text(encoding="utf-8-sig"):
                bad.append(str(path.relative_to(ROOT)))
    assert bad == []


def test_position_table_matches_readme():
    block = _readme_block("positions")
    for label, first, middle, last, only in re.findall(
            r"^\|\s*`(\w+)`\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", block, re.M):
        counts = Counter(_position(s["index"], len(i["working"])) for i in ITEMS
                         for s in i["working"] if s["label"] == label)
        assert [counts["first"], counts["middle"], counts["last"], counts["only"]] == \
            [int(first), int(middle), int(last), int(only)], label
