"""Recompute the arithmetic in the dataset.

Two checks:

1. Steps. Every numerical relation written in a step labelled correct, such
   as "240 - 36 = 204", "sqrt(51) = 7.14" or "13 < 15.5", must be true.
   Steps tagged with the arith.slip misconception must contain a false one.
   A relation is only checked when both sides are purely numerical; steps
   that are algebraic or written in words are counted as not checkable.
2. Answers. Each item's answer is checked against an independent
   computation from the question, stored in data/answer_checks.json.
   Depending on the kind of question, the check substitutes the answer into
   the question's equation, compares two expressions at sample points, or
   recomputes the value.

Usage:
    python tools/check_arithmetic.py            # summary, exit 1 on any failure
    python tools/check_arithmetic.py --list     # also list what can't be checked
"""

import argparse
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.mathcheck import (MathError, decimals, evaluate, join_thousands,  # noqa: E402
                             mixed_numbers, normalise, to_expression)
from tools.validate import load_items  # noqa: E402

CHECKS_PATH = ROOT / "data" / "answer_checks.json"

# ======================================================================= steps

_ALLOWED_NAMES = ("asin", "acos", "atan", "sqrt", "sin", "cos", "tan", "pi")
_NUMERIC = re.compile(r"[\d.\s+\-*/()]*")
_WORD_PREFIX = re.compile(r"^(?:[A-Za-z][A-Za-z']+\s+)+((?:\d|\(|sqrt|pi).*)$")
_UNIT_SUFFIX = re.compile(r"^(.*?\d[\d.)]*)\s+[A-Za-z][A-Za-z/ ]*(?:\*\*[23])?$")
_CLAUSE_SPLIT = re.compile(r",|;|:| so | and | because | which | gives | then ")


def _is_numeric(text):
    if not text or not re.search(r"\d", text):
        return False
    stripped = text
    for name in _ALLOWED_NAMES:
        stripped = stripped.replace(name, " ")
    return bool(_NUMERIC.fullmatch(stripped))


def _side_value(text, left):
    """(value, tolerance) for one side of a relation, or None if not numeric."""
    text = text.strip()
    truncated = text.endswith("...")
    text = text.replace("...", "").strip()
    if not _is_numeric(text):
        m = (_WORD_PREFIX if left else _UNIT_SUFFIX).match(text)
        if not m or not _is_numeric(m.group(1).strip()):
            return None
        text = m.group(1).strip()
    try:
        value = evaluate(to_expression(text))
    except MathError:
        return None
    if isinstance(value, bool):
        return None
    plain = re.fullmatch(r"-?\d+(?:\.\d+)?", text.replace(" ", ""))
    if truncated:
        tol = 10 ** -decimals(text)          # 1.666... may be cut off anywhere
    elif plain:
        tol = 0.5 * 10 ** -decimals(text)    # a rounded value
    else:
        tol = 0.0
    return value, tol


def _percent(left, right):
    """Handle % signs. Returns (left, right) or None to skip the pair."""
    bare = re.compile(r"^\s*-?\d+(?:\.\d+)?\s*%\s*$")
    lp, rp = "%" in left, "%" in right
    if lp and rp:
        return left.replace("%", ""), right.replace("%", "")
    if lp or rp:
        pct, other = (left, right) if lp else (right, left)
        if bare.match(pct) and "100" in other:
            return left.replace("%", ""), right.replace("%", "")
        return None
    return left, right


def relations(step_text):
    """Every checkable numerical relation in a step: (text, holds) pairs."""
    text = normalise(step_text)
    text = re.sub(r"(\d+(?:\.\d+)?)% of", r"(\1/100)*", text)
    text = join_thousands(mixed_numbers(text))
    found = []
    for clause in _CLAUSE_SPLIT.split(text):
        if "±" in clause or not re.search(r"\d", clause):
            continue
        if re.search(r"(?<![<>!])=(?!=)", clause):
            sides = re.split(r"(?<![<>!])=(?!=)", clause)
            for left, right in zip(sides, sides[1:]):
                pair = _percent(left, right)
                if pair is None:
                    continue
                lv, rv = _side_value(pair[0], True), _side_value(pair[1], False)
                if lv is None or rv is None:
                    continue
                (a, ta), (b, tb) = lv, rv
                tol = max(ta, tb) + 1e-9 * max(1.0, abs(a), abs(b))
                holds = abs(a - b) <= tol
                if not holds:
                    # A running calculation, "12 + 15 + 21 = 48 ÷ 3", is read
                    # as 48 carried into the next calculation.
                    m = re.match(r"\s*(-?\d+(?:\.\d+)?)\s*[-+*/]", pair[1])
                    if m and abs(float(m.group(1)) - a) <= 1e-9 * max(1.0, abs(a)):
                        holds = True
                found.append((f"{left.strip()} = {right.strip()}", holds))
        elif re.search(r"[<>]", clause):
            parts = re.split(r"(<=|>=|<|>)", clause)
            sides, ops = parts[0::2], parts[1::2]
            values = [_side_value(s, i == 0) for i, s in enumerate(sides)]
            if any(v is None for v in values):
                continue
            expr = " ".join(f"{v[0]!r} {op}" for v, op in zip(values, ops)) + f" {values[-1][0]!r}"
            found.append((clause.strip(), bool(evaluate(expr))))
    return found



# ---------------------------------------------------------- algebraic steps

_SAMPLES = [-2.7, -1.3, 0.6, 1.9, 3.4, 5.1]


def algebraic_form(text):
    """An algebraic step in a single variable, with no words, or None.

    Returns (kind, payload, variable) where kind is 'expr' (payload: an
    expression), 'eq' (payload: left and right expressions) or 'roots'
    (payload: a list of values, from 'x = a or x = b').
    """
    s = normalise(text).strip()
    bare = s
    for name in _ALLOWED_NAMES:
        bare = bare.replace(name, " ")
    bare = re.sub(r"\bor\b", " ", bare)
    if re.search(r"[A-Za-z]{2,}", bare) or re.search(r"[<>±,;:%]|\.\.\.", s):
        return None
    letters = set(re.findall(r"[A-Za-z]", bare))
    if len(letters) != 1:
        return None
    var = letters.pop()
    try:
        if re.search(r"\bor\b", s):
            values = []
            for part in re.split(r"\bor\b", s):
                m = re.fullmatch(r"\s*" + var + r"\s*=\s*(.+?)\s*", part)
                if not m:
                    return None
                values.append(evaluate(to_expression(m.group(1))))
            return ("roots", values, var)
        if s.count("=") > 1:
            return None
        if "=" in s:
            left, right = s.split("=")
            if not left.strip() or not right.strip():
                return None
            form = ("eq", (to_expression(left), to_expression(right)), var)
            m = re.fullmatch(r"\s*" + var + r"\s*=\s*(-?\d+\.\d+)\s*", s)
            if m:  # a solution written as a decimal, possibly rounded
                form = ("eq", form[1], var, decimals(m.group(1)), float(m.group(1)))
        else:
            form = ("expr", to_expression(s), var)
        if any(d is None for d in _differences(form)):
            return None
        return form
    except MathError:
        return None


def _differences(form):
    """For each sample point, (value, scale): the expression's value, or for an
    equation left minus right, with the size of the numbers involved."""
    out = []
    for x in _SAMPLES:
        env = {form[2]: x}
        try:
            if form[0] == "expr":
                v = evaluate(form[1], env)
                out.append((v, max(1.0, abs(v))))
            else:
                a, b = evaluate(form[1][0], env), evaluate(form[1][1], env)
                out.append((a - b, max(1.0, abs(a), abs(b))))
        except MathError:
            out.append(None)
    return out


def _zero(d):
    return d is not None and abs(d[0]) <= 1e-9 * d[1]


def _eq_at(form, x):
    env = {form[2]: x}
    return evaluate(form[1][0], env) - evaluate(form[1][1], env)


def follows(current, earlier):
    """True if the current step is equivalent to an earlier step or the question."""
    try:
        return _follows(current, earlier)
    except MathError:
        return False


def _follows(current, earlier):
    if current[2] != earlier[2] or earlier[0] == "roots":
        return False
    if current[0] == "roots":
        if earlier[0] != "eq":
            return False
        return all(abs(_eq_at(earlier, r)) <= 1e-9 * max(1.0, abs(r)) for r in current[1])
    if current[0] != earlier[0]:
        return False
    if current[0] == "eq" and len(current) == 5:
        # 'x = 15.33': compare with the earlier equation's root, if it is linear.
        f0, f1, f2 = (_eq_at(earlier, t) for t in (0.0, 1.0, 2.0))
        if abs((f2 - f1) - (f1 - f0)) <= 1e-9 * max(1.0, abs(f1)) and f1 != f0:
            root = -f0 / (f1 - f0)
            return abs(root - current[4]) <= 0.5 * 10 ** -current[3] + 1e-9
    a, b = _differences(current), _differences(earlier)
    pairs = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]
    if len(pairs) < 4:
        return False
    if current[0] == "expr":
        return all(abs(x[0] - y[0]) <= 1e-9 * max(x[1], y[1]) for x, y in pairs)
    # Equations: one must be a non-zero constant multiple of the other.
    if any(_zero(y) != _zero(x) for x, y in pairs):
        return False
    ratios = [x[0] / y[0] for x, y in pairs if not _zero(y)]
    if not ratios or ratios[0] == 0:
        return False
    return all(abs(r - ratios[0]) <= 1e-7 * abs(ratios[0]) for r in ratios)


def is_identity(form):
    return form[0] == "eq" and all(_zero(d) for d in _differences(form))


def question_form(spec):
    """The question's own equation or expression, from its answer check."""
    if spec is None:
        return None
    if spec["kind"] == "solve":
        return ("eq", (spec["lhs"], spec["rhs"]), spec["var"])
    if spec["kind"] == "identity":
        names = _variables(spec["expr"])
        if len(names) == 1:
            return ("expr", spec["expr"], names[0])
    return None

def check_steps(items, checks=None):
    report = {"failures": [], "slip_not_false": [], "slip_unverifiable": [],
              "correct_steps": 0, "correct_checked": 0, "relations": 0,
              "items_without_checked_steps": []}
    checks = checks or {}
    report["algebraic_checked"] = 0
    for item in items:
        checked_any = False
        start = question_form(checks.get(item["item_id"]))
        earlier = [start] if start else []
        chain_complete = start is not None
        for s in item["working"]:
            rels = relations(s["text"])
            form = algebraic_form(s["text"]) if not rels else None
            if s["label"] == "correct":
                report["correct_steps"] += 1
                if rels:
                    report["relations"] += len(rels)
                for rel, holds in rels:
                    if not holds:
                        report["failures"].append(f"{item['item_id']} step {s['index']}: {rel} is false")
                algebra_ok = None
                if form is not None:
                    if is_identity(form) or any(follows(form, e) for e in earlier):
                        algebra_ok = True
                    elif chain_complete:
                        algebra_ok = False
                        report["failures"].append(
                            f"{item['item_id']} step {s['index']}: {s['text']!r} does not follow from the question or an earlier step")
                if algebra_ok:
                    report["algebraic_checked"] += 1
                if rels or algebra_ok is not None:
                    report["correct_checked"] += 1
                    checked_any = True
            if form is not None and form[0] != "roots":
                earlier.append(form)
            elif form is None:
                chain_complete = False
            elif s["misconception"] == "arith.slip":
                if not rels:
                    report["slip_unverifiable"].append(f"{item['item_id']} step {s['index']}: {s['text']}")
                elif all(holds for _, holds in rels):
                    report["slip_not_false"].append(f"{item['item_id']} step {s['index']}: {s['text']}")
        if not checked_any:
            report["items_without_checked_steps"].append(item["item_id"])
    return report


# ===================================================================== answers

def answer_numbers(answer):
    """The numbers in an answer, in order, as (value, decimals) pairs."""
    s = re.sub(r"\([A-Za-z ]+\)", "", answer)
    s = re.sub(r"\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)", r"\1; \2", s)
    s = normalise(s.replace("π", "@"))
    s = mixed_numbers(join_thousands(s))
    out = []
    for part in re.split(r",|;| or | and | when | to |<=|>=|<|>", s):
        p = part.strip()
        p = re.sub(r"^[A-Za-z]\s*=\s*", "", p)
        p = re.sub(r"^(?:[A-Za-z][A-Za-z\-']*:?\s+)+", "", p)
        if "±" in p:
            a, b = p.split("±")
            av, bv = evaluate(to_expression(a)), evaluate(to_expression(b))
            out += [(av + bv, 0), (av - bv, 0)]
            continue
        p = re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", p)
        p = re.sub(r"\s*[A-Za-z].*$", "", p).replace("%", "").strip()
        if not re.search(r"\d", p):
            continue
        out.append((evaluate(to_expression(p.replace("@", "pi"))), decimals(p)))
    return out


def _close(expected, got, dec, spec):
    if "tol" in spec:
        tol = spec["tol"]
    elif spec.get("rounded") or dec:
        tol = 0.5 * 10 ** -dec
    else:
        tol = 0.0
    tol += 1e-9 * max(1.0, abs(expected))
    return abs(expected - got) <= tol


def _rhs(answer):
    return to_expression(answer.split("=", 1)[1] if "=" in answer else answer)


def _samples(names, seed, n=6, low=1.0, high=9.0):
    rng = random.Random(seed)
    for _ in range(n * 20):
        yield {v: round(rng.uniform(low, high), 3) for v in names}


def _variables(expr):
    return sorted(set(re.findall(r"\b([A-Za-z])\b", expr)) - {"e"})


def check_answer(item, spec):
    """Return None if the answer checks out, otherwise a reason string."""
    answer = item["question"]["answer"]
    kind = spec["kind"]

    if kind == "manual":
        return None

    if kind == "number":
        nums = answer_numbers(answer)
        if len(nums) != 1:
            return f"expected one number in {answer!r}, found {len(nums)}"
        want = evaluate(spec["expr"])
        return None if _close(want, nums[0][0], nums[0][1], spec) else f"{answer!r} but the question gives {want}"

    if kind == "values":
        nums = answer_numbers(answer)
        wants = [evaluate(e) for e in spec["exprs"]]
        if len(nums) != len(wants):
            return f"expected {len(wants)} numbers in {answer!r}, found {len(nums)}"
        for (got, dec), want in zip(nums, wants):
            if not _close(want, got, dec, spec):
                return f"{answer!r}: {got} should be {want}"
        return None

    if kind == "solve":
        nums = answer_numbers(answer)
        if len(nums) != spec.get("count", 1):
            return f"expected {spec.get('count', 1)} solution(s) in {answer!r}, found {len(nums)}"
        if len({round(v, 9) for v, _ in nums}) != len(nums):
            return f"repeated solution in {answer!r}"
        for value, _ in nums:
            env = {spec["var"]: value}
            if abs(evaluate(spec["lhs"], env) - evaluate(spec["rhs"], env)) > spec.get("tol", 1e-9):
                return f"{spec['var']} = {value} does not satisfy the equation"
        return None

    if kind == "system":
        env = {}
        for part in answer.split(","):
            var, val = part.split("=")
            env[var.strip()] = evaluate(to_expression(val))
        for lhs, rhs in spec["equations"]:
            if abs(evaluate(lhs, env) - evaluate(rhs, env)) > 1e-9:
                return f"{answer!r} does not satisfy {lhs} = {rhs}"
        return None

    if kind == "identity":
        expr = to_expression(answer)
        names = _variables(spec["expr"])
        for env in list(_samples(names, 1, low=-4, high=4))[:6]:
            if abs(evaluate(expr, env) - evaluate(spec["expr"], env)) > 1e-6 * max(1, abs(evaluate(spec["expr"], env))):
                return f"{answer!r} is not equal to {spec['expr']}"
        return None

    if kind == "formula":
        subject, rhs = [p.strip() for p in answer.split("=", 1)]
        if subject != spec["subject"]:
            return f"subject is {subject!r}, expected {spec['subject']!r}"
        rhs = to_expression(rhs)
        names = [v for v in _variables(rhs + " " + spec["lhs"] + " " + spec["rhs"]) if v != subject]
        good = 0
        for env in _samples(names, 2):
            try:
                env[subject] = evaluate(rhs, env)
                lhs_v, rhs_v = evaluate(spec["lhs"], env), evaluate(spec["rhs"], env)
            except MathError:
                continue
            if abs(lhs_v - rhs_v) > 1e-6 * max(1, abs(lhs_v)):
                return f"{answer!r} does not satisfy {spec['lhs']} = {spec['rhs']}"
            good += 1
            if good == 5:
                return None
        return "could not find valid sample values"

    if kind in ("inequality", "integer_set"):
        var = spec["var"]
        if kind == "inequality":
            ans = to_expression(answer)
            points = [k / 20 for k in range(-600, 601)]
            for x in points:
                if bool(evaluate(ans, {var: x})) != bool(evaluate(spec["condition"], {var: x})):
                    return f"{answer!r} and the question differ at {var} = {x}"
            return None
        want = sorted(n for n in range(-100, 101) if evaluate(spec["condition"], {var: n}))
        got = sorted(int(round(v)) for v, _ in answer_numbers(answer))
        return None if got == want else f"{answer!r} should be {want}"

    if kind == "prime_factorisation":
        expr = to_expression(answer)
        if evaluate(expr) != spec["n"]:
            return f"{answer!r} is not {spec['n']}"
        for factor in re.split(r"(?<!\*)\*(?!\*)", expr):
            base = int(factor.split("**")[0].strip())
            if base < 2 or any(base % d == 0 for d in range(2, int(base ** 0.5) + 1)):
                return f"{base} is not prime"
        return None

    if kind == "sequence":
        expr = to_expression(answer)
        for n, term in enumerate(spec["terms"], 1):
            if abs(evaluate(expr, {"n": n}) - term) > 1e-9:
                return f"{answer!r} gives {evaluate(expr, {'n': n})} for term {n}, not {term}"
        return None

    if kind == "line":
        f = _rhs(answer)
        x0, y0 = spec["point"]
        grad = evaluate(f, {"x": 1}) - evaluate(f, {"x": 0})
        if abs(evaluate(f, {"x": x0}) - y0) > 1e-9:
            return f"{answer!r} does not pass through ({x0}, {y0})"
        if abs(grad - evaluate(spec["gradient"])) > 1e-9:
            return f"{answer!r} has gradient {grad}"
        return None

    if kind == "mode_table":
        best = max(zip(spec["freqs"], spec["values"]))[1]
        got = answer_numbers(answer)
        return None if [v for v, _ in got] == [best] else f"{answer!r} should be {best}"

    if kind == "median_class":
        n = sum(spec["freqs"])
        position, running = (n + 1) / 2, 0
        for (low, high), f in zip(spec["groups"], spec["freqs"]):
            running += f
            if running >= position:
                break
        got = [v for v, _ in answer_numbers(answer)]
        return None if got == [low, high] else f"{answer!r} should be {low} to {high}"

    if kind == "clock":
        h, m = map(int, spec["start"].split(":"))
        target = h * 60 + m + evaluate(spec["add_minutes"])
        found = re.search(r"(\d{1,2}):(\d{2})\s*(am|pm)?", answer)
        if not found:
            return f"no time in {answer!r}"
        gh, gm = int(found.group(1)), int(found.group(2))
        if found.group(3) == "pm" and gh != 12:
            gh += 12
        return None if gh * 60 + gm == target else f"{answer!r} should be {target // 60}:{target % 60:02d}"

    return f"unknown check kind {kind!r}"


def load_checks(path=CHECKS_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["checks"]


def check_answers(items, checks):
    report = {"failures": [], "manual": [], "missing": [], "checked": 0}
    for item in items:
        spec = checks.get(item["item_id"])
        if spec is None:
            report["missing"].append(item["item_id"])
            continue
        if spec["kind"] == "manual":
            report["manual"].append(f"{item['item_id']}: {spec['reason']}")
            continue
        try:
            problem = check_answer(item, spec)
        except (MathError, ValueError, KeyError) as e:
            problem = f"check could not run: {e}"
        if problem:
            report["failures"].append(f"{item['item_id']}: {problem}")
        else:
            report["checked"] += 1
    extra = set(checks) - {i["item_id"] for i in items}
    report["failures"] += [f"{iid}: check for an item that does not exist" for iid in sorted(extra)]
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true", help="list what can't be checked")
    args = parser.parse_args(argv)

    items = load_items()
    checks = load_checks()
    steps = check_steps(items, checks)
    answers = check_answers(items, checks)

    print(f"Steps: {steps['correct_checked']} of {steps['correct_steps']} correct steps checked "
          f"({steps['relations']} numerical relations, {steps['algebraic_checked']} algebraic steps); "
          f"{len(steps['failures'])} problems.")
    print(f"Slip steps: {len(steps['slip_not_false'])} tagged arith.slip with no false arithmetic; "
          f"{len(steps['slip_unverifiable'])} with nothing checkable.")
    print(f"Answers: {answers['checked']} of {len(items)} checked; {len(answers['failures'])} wrong; "
          f"{len(answers['manual'])} not mechanically checkable; {len(answers['missing'])} with no check.")

    problems = steps["failures"] + steps["slip_not_false"] + answers["failures"] + \
        [f"{i}: no answer check" for i in answers["missing"]]
    for p in problems:
        print("FAIL", p)
    if args.list:
        print("\nAnswers that can't be checked mechanically:")
        for m in answers["manual"] or ["(none)"]:
            print("  " + m)
        print("\nArith.slip steps with nothing checkable:")
        for m in steps["slip_unverifiable"] or ["(none)"]:
            print("  " + m)
        print("\nItems with no checkable arithmetic in any correct step:")
        print("  " + (", ".join(steps["items_without_checked_steps"]) or "(none)"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
