"""Small, safe tools for reading and evaluating the maths written in items.

Nothing here calls eval(). Expressions are parsed with the ast module and only
arithmetic, comparisons, a few named functions and named variables are
allowed. Angles in trigonometric functions are in degrees, as in the items.
"""

import ast
import math
import operator
import re

# ---------------------------------------------------------------- evaluation

_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow}
_UNARY = {ast.USub: operator.neg, ast.UAdd: operator.pos}
_CMP = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt,
        ast.GtE: operator.ge, ast.Eq: operator.eq}

FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": lambda d: math.sin(math.radians(d)),
    "cos": lambda d: math.cos(math.radians(d)),
    "tan": lambda d: math.tan(math.radians(d)),
    "asin": lambda v: math.degrees(math.asin(v)),
    "acos": lambda v: math.degrees(math.acos(v)),
    "atan": lambda v: math.degrees(math.atan(v)),
    "gcd": lambda a, b: math.gcd(int(a), int(b)),
    "lcm": lambda a, b: abs(int(a) * int(b)) // math.gcd(int(a), int(b)),
}
CONSTANTS = {"pi": math.pi}


class MathError(ValueError):
    pass


def evaluate(expr, env=None):
    """Evaluate a Python-syntax arithmetic expression safely."""
    env = dict(CONSTANTS, **(env or {}))
    try:
        tree = ast.parse(expr.strip(), mode="eval")
    except SyntaxError as e:
        raise MathError(f"cannot parse {expr!r}") from e

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) \
                and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.Name):
            if node.id in env:
                return env[node.id]
            raise MathError(f"unknown name {node.id!r}")
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 50:
                raise MathError("power too large")
            return _BIN[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
            return _UNARY[type(node.op)](ev(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id in FUNCTIONS and not node.keywords:
            return FUNCTIONS[node.func.id](*[ev(a) for a in node.args])
        if isinstance(node, ast.Compare) and all(type(o) in _CMP for o in node.ops):
            left = ev(node.left)
            for op, comp in zip(node.ops, node.comparators):
                right = ev(comp)
                if not _CMP[type(op)](left, right):
                    return False
                left = right
            return True
        raise MathError(f"unsupported expression {expr!r}")

    try:
        value = ev(tree)
    except (ZeroDivisionError, OverflowError, TypeError) as e:
        raise MathError(f"cannot evaluate {expr!r}: {e}") from e
    except ValueError as e:
        if isinstance(e, MathError):
            raise
        raise MathError(f"cannot evaluate {expr!r}: {e}") from e
    if isinstance(value, complex):
        raise MathError(f"complex value from {expr!r}")
    return value


# ---------------------------------------------------------------- reading text

_SYMBOLS = [("×", "*"), ("÷", "/"), ("−", "-"), ("≤", "<="), ("≥", ">="), ("π", "pi"),
            ("^", "**"), ("£", ""), ("°", ""), ("…", "..."), ("θ", "t")]
_INVERSE_TRIG = [("sin**-1", "asin"), ("cos**-1", "acos"), ("tan**-1", "atan")]
_NAMES = sorted(list(FUNCTIONS) + list(CONSTANTS), key=len, reverse=True)


def normalise(text):
    """Convert the plain-text notation used in items into Python syntax."""
    for a, b in _SYMBOLS:
        text = text.replace(a, b)
    for a, b in _INVERSE_TRIG:
        text = text.replace(a, b)
    # "sin 30" -> "sin(30)"
    text = re.sub(r"\b(sin|cos|tan) ?(-?\d+(?:\.\d+)?)", r"\1(\2)", text)
    return text


def add_implicit_multiplication(expr):
    """'2x(3 + y)' -> '2*x*(3 + y)', keeping function names and pi intact.

    Letters other than function names and pi are single-letter variables,
    so 'as' becomes 'a*s'.
    """
    tokens = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        m = re.match(r"\d+(?:\.\d+)?", expr[i:])
        if m:
            tokens.append(("num", m.group()))
            i += len(m.group())
            continue
        if c.isalpha():
            for name in _NAMES:
                if expr.startswith(name, i):
                    kind = "func" if name in FUNCTIONS else "num"
                    tokens.append((kind, name))
                    i += len(name)
                    break
            else:
                tokens.append(("num", c))
                i += 1
            continue
        if expr.startswith("**", i):
            tokens.append(("op", "**"))
            i += 2
            continue
        if expr.startswith("<=", i) or expr.startswith(">=", i):
            tokens.append(("op", expr[i:i + 2]))
            i += 2
            continue
        tokens.append(("op", c) if c not in "()" else (c, c))
        i += 1
    out = []
    for k, (kind, tok) in enumerate(tokens):
        if out:
            prev_kind, _ = tokens[k - 1]
            if prev_kind in ("num", ")") and kind in ("num", "func", "("):
                out.append("*")
        out.append(tok)
    return " ".join(out)


def to_expression(text):
    return add_implicit_multiplication(normalise(text))


_NUM = r"-?\d+(?:\.\d+)?"


def mixed_numbers(text):
    """'3 1/4' -> '(3+1/4)' and '-2 1/3' -> '(-2-1/3)'."""
    def repl(m):
        whole, num, den = m.group(1), m.group(2), m.group(3)
        sign = "-" if whole.startswith("-") else "+"
        return f"({whole}{sign}{num}/{den})"
    return re.sub(r"(-?\d+) (\d+)/(\d+)", repl, text)


def join_thousands(text):
    """'12 266' -> '12266' (a space used as a thousands separator)."""
    return re.sub(r"(?<![\d./])(\d{1,3}) (\d{3})(?![\d/])", r"\1\2", text)


def decimals(text):
    m = re.search(r"\.(\d+)", text)
    return len(m.group(1)) if m else 0
