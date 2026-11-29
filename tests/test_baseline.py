"""The baseline's rules, and that its published results are current."""

import json
import re
from pathlib import Path

import pytest

from baseline.baseline import answer_reached, false_equation, predict_item
from eval.evaluate import check_predictions, evaluate, to_markdown
from tools.validate import load_items

ROOT = Path(__file__).resolve().parent.parent
ITEMS = load_items()


@pytest.mark.parametrize("text, expected", [
    ("240 - 36 = 194", True),
    ("240 - 36 = 204", False),
    ("10 ÷ 6 = 1.666...", False),
    ("sqrt(169) = 13", False),
    ("(-2)^2 = -4", True),
    ("12 + 15 + 21 = 48 ÷ 3 = 16", True),  # a running calculation is read literally
    ("x = 2(3.5) - 4 = 3", False),        # algebra on the left is not checked
    ("10% of 240 = 24", False),           # words are not checked
])
def test_false_equation(text, expected):
    assert false_equation(text) is expected


def test_answer_reached():
    assert answer_reached("x = -6 or x = 4", "x = -6 or x = 4")
    assert not answer_reached("x = 7 or x = 2", "x = -7 or x = 2")
    assert answer_reached("£12 266", "£12 266")


def test_predicts_every_step_and_never_ambiguous():
    preds = [predict_item(i) for i in ITEMS]
    assert check_predictions(preds, ITEMS) == []
    for item, p in zip(ITEMS, preds):
        assert [s["index"] for s in p["steps"]] == [s["index"] for s in item["working"]]
        assert all(s["label"] != "ambiguous" for s in p["steps"])


def test_committed_predictions_are_current():
    with open(ROOT / "baseline" / "predictions.jsonl", encoding="utf-8") as f:
        committed = [json.loads(line) for line in f if line.strip()]
    assert committed == [predict_item(i) for i in ITEMS], "run python baseline/baseline.py"


def test_readme_results_are_current():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    m = re.search(r"<!-- baseline-results:start -->(.*?)<!-- baseline-results:end -->", text, re.S)
    assert m, "README.md has no baseline-results block"
    fresh = to_markdown(evaluate(ITEMS, [predict_item(i) for i in ITEMS]))
    assert m.group(1).strip() == fresh.strip(), "update the README with python eval/evaluate.py --pred baseline/predictions.jsonl"
