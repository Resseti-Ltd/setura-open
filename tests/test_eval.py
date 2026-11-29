"""The evaluation script's numbers on small, hand-checked cases."""

import pytest

from eval.evaluate import check_predictions, evaluate, position


def _item(iid, labels):
    return {"item_id": iid, "working": [{"index": n, "label": lab} for n, lab in enumerate(labels, 1)]}


def _pred(iid, labels):
    return {"item_id": iid, "steps": [{"index": n, "label": lab} for n, lab in enumerate(labels, 1)]}


GOLD = [
    _item("item-0001", ["correct", "process_error"]),
    _item("item-0002", ["knowledge_gap", "correct"]),
    _item("item-0003", ["ambiguous"]),
]


def test_perfect_predictions():
    preds = [_pred(g["item_id"], [s["label"] for s in g["working"]]) for g in GOLD]
    m = evaluate(GOLD, preds)["all_steps"]
    assert m["accuracy"] == 1.0
    assert m["macro_f1"] == 1.0
    assert m["pe_vs_kg"]["type_accuracy"] == 1.0


def test_swapped_error_types():
    preds = [_pred("item-0001", ["correct", "knowledge_gap"]),
             _pred("item-0002", ["process_error", "correct"]),
             _pred("item-0003", ["ambiguous"])]
    m = evaluate(GOLD, preds)["all_steps"]
    assert m["accuracy"] == pytest.approx(3 / 5)
    assert m["pe_vs_kg"]["pe_predicted_as_kg"] == 1
    assert m["pe_vs_kg"]["kg_predicted_as_pe"] == 1
    assert m["pe_vs_kg"]["type_accuracy"] == 0.0
    # Both errors were still detected as errors.
    assert m["error_detection"]["recall"] == 1.0
    assert m["confusion"]["process_error"]["KG"] == 1


def test_all_correct_predictions():
    preds = [_pred(g["item_id"], ["correct"] * len(g["working"])) for g in GOLD]
    m = evaluate(GOLD, preds)["all_steps"]
    assert m["accuracy"] == pytest.approx(2 / 5)
    assert m["per_label"]["correct"]["recall"] == 1.0
    assert m["per_label"]["correct"]["precision"] == pytest.approx(2 / 5)
    assert m["per_label"]["process_error"]["f1"] == 0.0


def test_missing_steps_count_as_wrong():
    preds = [_pred("item-0001", ["correct"])]  # one step only, two items absent
    m = evaluate(GOLD, preds)["all_steps"]
    assert m["steps"] == 5
    assert m["accuracy"] == pytest.approx(1 / 5)
    assert m["confusion"]["process_error"]["missing"] == 1


def test_excluding_ambiguous():
    preds = [_pred(g["item_id"], [s["label"] for s in g["working"]]) for g in GOLD]
    x = evaluate(GOLD, preds)["excluding_ambiguous"]
    assert x["steps"] == 4
    assert x["per_label"]["ambiguous"]["support"] == 0


def test_bad_predictions_are_reported():
    preds = [{"item_id": "item-0001", "steps": [{"index": 1, "label": "slip"}]},
             _pred("item-0042", ["correct"]),
             _pred("item-0002", ["correct", "correct", "correct"])]
    problems = check_predictions(preds, GOLD)
    assert any("slip" in p for p in problems)
    assert any("unknown item_id" in p for p in problems)
    assert any("no step" in p for p in problems)


def test_position():
    assert position(1, 1) == "only"
    assert position(1, 3) == "first"
    assert position(2, 3) == "middle"
    assert position(3, 3) == "last"


def test_recall_by_position():
    gold = [_item("item-0001", ["knowledge_gap", "correct", "knowledge_gap"]),
            _item("item-0002", ["correct", "knowledge_gap", "correct"])]
    preds = [_pred("item-0001", ["knowledge_gap", "correct", "correct"]),
             _pred("item-0002", ["correct", "correct", "correct"])]
    r = evaluate(gold, preds)["recall_by_position"]["knowledge_gap"]
    assert (r["first"]["hits"], r["first"]["support"]) == (1, 1)
    assert (r["middle"]["hits"], r["middle"]["support"]) == (0, 1)
    assert (r["last"]["hits"], r["last"]["support"]) == (0, 1)
    assert r["only"]["support"] == 0
