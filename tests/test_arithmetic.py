"""The arithmetic in the dataset is right, and the checker can tell when it isn't."""

import copy
import re

import pytest

from tools.check_arithmetic import (algebraic_form, answer_numbers, check_answer,
                                    check_answers, check_steps, follows, load_checks,
                                    relations)
from tools.validate import load_items

ITEMS = load_items()
CHECKS = load_checks()


# ------------------------------------------------------------ the dataset

def test_every_item_has_an_answer_check():
    assert sorted(CHECKS) == sorted(i["item_id"] for i in ITEMS)


def test_every_answer_is_right():
    report = check_answers(ITEMS, CHECKS)
    assert report["failures"] == []
    assert report["missing"] == []


def test_arithmetic_in_correct_steps_is_right():
    report = check_steps(ITEMS, CHECKS)
    assert report["failures"] == []


def test_arithmetic_slips_are_really_wrong():
    report = check_steps(ITEMS, CHECKS)
    assert report["slip_not_false"] == []


# ------------------------------------------------------------ the checker

@pytest.mark.parametrize("text, expected", [
    ("240 - 36 = 204", [True]),
    ("240 - 36 = 194", [False]),
    ("360 ÷ 24 = 16", [False]),
    ("sqrt(51) = 7.14", [True]),
    ("2 × π × 3 = 18.849...", [True]),
    ("20% of 150 = 30", [True]),
    ("10% = 26", []),                       # a bare percentage needs context
    ("96 ÷ 544 × 100 = 17.6%", [True]),
    ("12 + 15 + 21 = 48 ÷ 3 = 16", [True, True]),  # running calculation
    ("x + 2 = 7", []),                      # algebra is not read as arithmetic
    ("Total = 40 + 54 = 94 cm^2", [True]),
    ("13 < 15.5 and 15.5 ≤ 25", [True, True]),
    ("θ = tan^-1(0.2) = 11.31", [True]),
    ("78/20 = 3 18/20 = 3 9/10", [True, True]),
])
def test_relations(text, expected):
    assert [holds for _, holds in relations(text)] == expected


def test_algebraic_follow_through():
    q = ("eq", ("7*x - 4", "3*x + 18"), "x")
    assert follows(algebraic_form("4x = 22"), q)
    assert follows(algebraic_form("x = 5.5"), q)
    assert not follows(algebraic_form("4x = 23"), q)
    expr = ("expr", "(x+3)*(x+7)", "x")
    assert follows(algebraic_form("x^2 + 10x + 21"), expr)
    assert not follows(algebraic_form("x^2 + 10x + 12"), expr)
    roots = algebraic_form("x = -6 or x = 4")
    assert follows(roots, algebraic_form("(x + 6)(x - 4) = 0"))
    assert not follows(roots, algebraic_form("(x - 6)(x + 4) = 0"))
    assert follows(algebraic_form("x = 15.33"), algebraic_form("3x = 46"))  # rounded root


def test_answer_numbers():
    assert [v for v, _ in answer_numbers("Amir £45, Beth £27")] == [45, 27]
    assert answer_numbers("3 1/4")[0][0] == pytest.approx(3.25)
    assert answer_numbers("£12 266")[0][0] == 12266
    assert answer_numbers("36π cm^2")[0][0] == pytest.approx(36 * 3.141592653589793)
    assert [round(v, 6) for v, _ in answer_numbers("x = 4 ± sqrt(13)")] == [round(4 + 13 ** 0.5, 6), round(4 - 13 ** 0.5, 6)]
    assert [v for v, _ in answer_numbers("Gradient 4, y-intercept (0, -3)")] == [4, 0, -3]


def test_a_wrong_answer_is_caught():
    for item in ITEMS[:40]:
        bad = copy.deepcopy(item)
        nums = re.findall(r"\d+", bad["question"]["answer"])
        if not nums:
            continue
        bad["question"]["answer"] = bad["question"]["answer"].replace(nums[0], str(int(nums[0]) + 7), 1)
        assert check_answer(bad, CHECKS[item["item_id"]]) is not None, item["item_id"]


def test_corrupted_steps_are_caught():
    # Change one number in every checked correct step; nearly all must be flagged.
    bad, corrupted = copy.deepcopy(ITEMS), 0
    for item in bad:
        for s in item["working"]:
            matches = list(re.finditer(r"(?<![\d.])(\d+)(?![\d.])", s["text"]))
            if s["label"] == "correct" and relations(s["text"]) and matches:
                last = matches[-1]
                s["text"] = s["text"][:last.start()] + str(int(last.group()) + 1) + s["text"][last.end():]
                corrupted += 1
    flagged = len(check_steps(bad, CHECKS)["failures"])
    assert corrupted > 100
    assert flagged >= 0.8 * corrupted
