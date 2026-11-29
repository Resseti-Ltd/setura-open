"""The validator must catch the problems it claims to catch."""

import copy

import pytest

from tools.schema_check import Validator
from tools.validate import check_item, check_question, load_misconceptions

QUESTION = {
    "schema_version": "1.0",
    "question_id": "test-0001",
    "tags": ["subject:maths"],
    "topic": "linear_equations",
    "question_text": "Solve 2x + 1 = 7.",
    "answer": "x = 3",
    "answer_kind": "equation",
    "total_marks": 2,
    "calculator": False,
    "working_required": False,
    "paths": [{
        "path_id": "main",
        "label": "Standard method",
        "criteria": [
            {"id": "M1", "code": "M1", "type": "M", "marks": 1, "description": "2x = 6", "depends_on": []},
            {"id": "A1", "code": "A1", "type": "A", "marks": 1, "description": "x = 3 only", "depends_on": ["M1"]},
        ],
    }],
}

ITEM = {
    "schema_version": "1.0",
    "item_id": "item-9999",
    "strand": "algebra",
    "tier": "foundation",
    "difficulty": "low",
    "question": QUESTION,
    "path_id": "main",
    "working": [
        {"index": 1, "text": "2x = 8", "label": "process_error", "criterion": "M1",
         "misconception": "arith.slip", "rationale": "7 - 1 worked out as 8."},
        {"index": 2, "text": "x = 4", "label": "correct", "criterion": "A1",
         "misconception": None, "rationale": "Follows from step 1."},
    ],
}

MIS = load_misconceptions()


def test_good_question_and_item_pass():
    assert check_question(QUESTION) == []
    assert check_item(ITEM, MIS) == []


def test_marks_must_add_up():
    q = copy.deepcopy(QUESTION)
    q["total_marks"] = 3
    assert any("add to 2" in e for e in check_question(q))


def test_unknown_dependency():
    q = copy.deepcopy(QUESTION)
    q["paths"][0]["criteria"][1]["depends_on"] = ["M9"]
    assert any("unknown criterion" in e for e in check_question(q))


def test_dependency_cycle():
    q = copy.deepcopy(QUESTION)
    q["paths"][0]["criteria"][0]["depends_on"] = ["A1"]
    assert any("cycle" in e for e in check_question(q))


def test_code_must_match_type():
    q = copy.deepcopy(QUESTION)
    q["paths"][0]["criteria"][0]["type"] = "B"
    assert any("has code M1 but type B" in e for e in check_question(q))


def test_schema_version_required():
    q = copy.deepcopy(QUESTION)
    del q["schema_version"]
    assert any("schema_version" in e for e in check_question(q))


def test_unexpected_field_rejected():
    q = copy.deepcopy(QUESTION)
    q["extra"] = 1
    assert any("unexpected field" in e for e in check_question(q))


def test_error_step_needs_criterion():
    it = copy.deepcopy(ITEM)
    it["working"][0]["criterion"] = None
    assert any("must reference a criterion" in e for e in check_item(it, MIS))


def test_criterion_must_exist_in_path():
    it = copy.deepcopy(ITEM)
    it["working"][0]["criterion"] = "B1"
    assert any("unknown criterion" in e for e in check_item(it, MIS))


def test_correct_step_cannot_name_misconception():
    it = copy.deepcopy(ITEM)
    it["working"][1]["misconception"] = "arith.slip"
    assert any("cannot name a misconception" in e for e in check_item(it, MIS))


def test_unknown_misconception():
    it = copy.deepcopy(ITEM)
    it["working"][0]["misconception"] = "not.a.category"
    assert any("unknown misconception" in e for e in check_item(it, MIS))


def test_step_indices_in_order():
    it = copy.deepcopy(ITEM)
    it["working"][1]["index"] = 3
    assert any("indices" in e for e in check_item(it, MIS))


def test_short_rationale_rejected():
    it = copy.deepcopy(ITEM)
    it["working"][0]["rationale"] = "slip"
    assert any("rationale" in e for e in check_item(it, MIS))


def test_unsupported_schema_keyword_raises(tmp_path):
    (tmp_path / "s.json").write_text('{"type": "object", "oneOf": []}')
    with pytest.raises(ValueError):
        Validator("s.json", schema_dir=tmp_path).errors({})
