"""A deliberately simple rule-based baseline.

For each item it uses only the student's working and the question's final
answer. It does not read the mark scheme, the topic or any list of
misconceptions. Three rules, applied in order:

  1. Arithmetic check. Any step containing a purely numerical equation that
     is false (for example "240 - 36 = 194") is labelled process_error.
  2. Answer check. If the last step contains every number in the correct
     answer, every step not caught by rule 1 is labelled correct.
  3. Fallback. If the answer is wrong and rule 1 found nothing, the first
     step is labelled knowledge_gap and the rest correct.

It never predicts ambiguous. See baseline/README.md for its known weaknesses.

Usage:
    python baseline/baseline.py [--items data/items.jsonl] [--out baseline/predictions.jsonl]
"""

import argparse
import ast
import json
import math
import operator
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

_REPLACEMENTS = [
    ("×", "*"), ("÷", "/"), ("−", "-"), ("^", "**"), ("£", ""),
    ("...", ""), ("…", ""), ("°", ""),
]

_ARITH = re.compile(r"(?:[0-9.+\-*/() ]|sqrt)*")
_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")

_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow,
}
_UNARY = {ast.USub: operator.neg, ast.UAdd: operator.pos}


def _normalise(text):
    for a, b in _REPLACEMENTS:
        text = text.replace(a, b)
    return text


def _evaluate(expr):
    """Evaluate a numerical expression safely. Returns None if it can't."""
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError:
        return None

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("power too large")
            return _BINOPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
            return _UNARY[type(node.op)](ev(node.operand))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "sqrt" and len(node.args) == 1):
            return math.sqrt(ev(node.args[0]))
        raise ValueError("unsupported expression")

    try:
        return ev(tree)
    except (ValueError, ZeroDivisionError, OverflowError, TypeError):
        return None


def _decimals(text):
    m = re.search(r"\.(\d+)\s*$", text.strip())
    return len(m.group(1)) if m else 0


def false_equation(step_text):
    """True if the step contains a numerical equation a = b that is false.

    Only pairs of neighbouring sides that are both purely numerical are
    checked. A right-hand side written to d decimal places is allowed to be
    out by up to 10^-d, so rounded and truncated values count as true.
    """
    sides = _normalise(step_text).split("=")
    for left, right in zip(sides, sides[1:]):
        left, right = left.strip(), right.strip()
        if not left or not right:
            continue
        if not (_ARITH.fullmatch(left) and _ARITH.fullmatch(right)):
            continue
        if not (re.search(r"\d", left) and re.search(r"\d", right)):
            continue
        a, b = _evaluate(left), _evaluate(right)
        if a is None or b is None:
            continue
        tolerance = 10 ** -_decimals(right) + 1e-9
        if abs(a - b) > tolerance:
            return True
    return False


def _numbers(text):
    return set(_NUMBER.findall(_normalise(text).replace(" ", "")))


def answer_reached(last_step, answer):
    wanted = _numbers(answer)
    return bool(wanted) and wanted <= _numbers(last_step)


def predict_item(item):
    steps = item["working"]
    labels = ["process_error" if false_equation(s["text"]) else "correct" for s in steps]
    if not answer_reached(steps[-1]["text"], item["question"]["answer"]):
        if "process_error" not in labels:
            labels[0] = "knowledge_gap"
    return {
        "item_id": item["item_id"],
        "steps": [{"index": s["index"], "label": lab} for s, lab in zip(steps, labels)],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run the rule-based baseline.")
    parser.add_argument("--items", default=str(ROOT / "data" / "items.jsonl"))
    parser.add_argument("--out", default=str(ROOT / "baseline" / "predictions.jsonl"))
    args = parser.parse_args(argv)

    with open(args.items, encoding="utf-8") as f:
        items = [json.loads(line) for line in f if line.strip()]
    with open(args.out, "w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(predict_item(item)) + "\n")
    print(f"Wrote predictions for {len(items)} items to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
