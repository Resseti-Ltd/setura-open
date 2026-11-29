"""Score step-label predictions against the gold labels.

Usage:
    python eval/evaluate.py --pred baseline/predictions.jsonl
    python eval/evaluate.py --pred my_preds.jsonl --gold data/items.jsonl --json

Predictions are JSONL, one line per item (schema/predictions.schema.json):
    {"item_id": "item-0001", "steps": [{"index": 1, "label": "correct"}, ...]}

Every gold step is scored. A step with no prediction counts as wrong and is
shown in the "missing" column of the confusion matrix. Predictions for
items or steps that are not in the gold data are an error.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.schema_check import Validator  # noqa: E402

LABELS = ["correct", "process_error", "knowledge_gap", "ambiguous"]
SHORT = {"correct": "C", "process_error": "PE", "knowledge_gap": "KG", "ambiguous": "AM", None: "missing"}
MISSING = None


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def check_predictions(preds, gold_items):
    """Return a list of problems with the predictions file."""
    v = Validator("predictions.schema.json")
    problems = []
    gold = {i["item_id"]: {s["index"] for s in i["working"]} for i in gold_items}
    seen = set()
    for n, p in enumerate(preds, 1):
        errs = v.errors(p)
        if errs:
            problems += [f"line {n}: {e}" for e in errs]
            continue
        iid = p["item_id"]
        if iid in seen:
            problems.append(f"line {n}: duplicate item_id {iid}")
        seen.add(iid)
        if iid not in gold:
            problems.append(f"line {n}: unknown item_id {iid}")
            continue
        idx = [s["index"] for s in p["steps"]]
        if len(idx) != len(set(idx)):
            problems.append(f"line {n}: duplicate step index in {iid}")
        extra = set(idx) - gold[iid]
        if extra:
            problems.append(f"line {n}: {iid} has no step(s) {sorted(extra)}")
    return problems


def pairs(gold_items, preds):
    """(gold_label, predicted_label or None) for every gold step."""
    by_item = {p["item_id"]: {s["index"]: s["label"] for s in p["steps"]} for p in preds}
    out = []
    for item in gold_items:
        pred = by_item.get(item["item_id"], {})
        for s in item["working"]:
            out.append((s["label"], pred.get(s["index"], MISSING)))
    return out


def _prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def metrics(pairs_):
    n = len(pairs_)
    correct = sum(g == p for g, p in pairs_)
    per_label = {}
    for lab in LABELS:
        tp = sum(g == lab and p == lab for g, p in pairs_)
        fp = sum(g != lab and p == lab for g, p in pairs_)
        fn = sum(g == lab and p != lab for g, p in pairs_)
        prec, rec, f1 = _prf(tp, fp, fn)
        per_label[lab] = {"precision": prec, "recall": rec, "f1": f1,
                          "support": sum(g == lab for g, _ in pairs_)}
    present = [lab for lab in LABELS if per_label[lab]["support"] > 0]
    macro_f1 = sum(per_label[lab]["f1"] for lab in present) / len(present) if present else 0.0

    cols = LABELS + [MISSING]
    matrix = {g: {SHORT[p]: sum(gg == g and pp == p for gg, pp in pairs_) for p in cols} for g in LABELS}

    # The distinction that matters: among steps that are process errors or
    # knowledge gaps in the gold data, how often is the type confused?
    pe_as_kg = sum(g == "process_error" and p == "knowledge_gap" for g, p in pairs_)
    kg_as_pe = sum(g == "knowledge_gap" and p == "process_error" for g, p in pairs_)
    pe_n = per_label["process_error"]["support"]
    kg_n = per_label["knowledge_gap"]["support"]
    both = [(g, p) for g, p in pairs_ if g in ("process_error", "knowledge_gap")
            and p in ("process_error", "knowledge_gap")]
    pe_vs_kg = {
        "pe_predicted_as_kg": pe_as_kg,
        "kg_predicted_as_pe": kg_as_pe,
        "pe_as_kg_rate": pe_as_kg / pe_n if pe_n else 0.0,
        "kg_as_pe_rate": kg_as_pe / kg_n if kg_n else 0.0,
        "steps_typed": len(both),
        "type_accuracy": sum(g == p for g, p in both) / len(both) if both else 0.0,
    }

    # Error detection: is the step wrong at all (any label except correct)?
    det_tp = sum(g != "correct" and p not in ("correct", MISSING) for g, p in pairs_)
    det_fp = sum(g == "correct" and p not in ("correct", MISSING) for g, p in pairs_)
    det_fn = sum(g != "correct" and p in ("correct", MISSING) for g, p in pairs_)
    dp, dr, df = _prf(det_tp, det_fp, det_fn)

    return {
        "steps": n,
        "accuracy": correct / n if n else 0.0,
        "macro_f1": macro_f1,
        "per_label": per_label,
        "confusion": matrix,
        "pe_vs_kg": pe_vs_kg,
        "error_detection": {"precision": dp, "recall": dr, "f1": df},
    }


POSITIONS = ["first", "middle", "last", "only"]


def position(index, n_steps):
    """Where a step sits in its working: first, middle, last, or the only step."""
    if n_steps == 1:
        return "only"
    if index == 1:
        return "first"
    if index == n_steps:
        return "last"
    return "middle"


def recall_by_position(gold_items, preds):
    """For each error label, recall split by where the gold step sits."""
    by_item = {p["item_id"]: {s["index"]: s["label"] for s in p["steps"]} for p in preds}
    table = {lab: {pos: [0, 0] for pos in POSITIONS} for lab in LABELS if lab != "correct"}
    for item in gold_items:
        pred = by_item.get(item["item_id"], {})
        n = len(item["working"])
        for s in item["working"]:
            if s["label"] == "correct":
                continue
            cell = table[s["label"]][position(s["index"], n)]
            cell[1] += 1
            cell[0] += pred.get(s["index"]) == s["label"]
    return {lab: {pos: {"hits": h, "support": n, "recall": h / n if n else None}
                  for pos, (h, n) in row.items()} for lab, row in table.items()}


def evaluate(gold_items, preds):
    all_pairs = pairs(gold_items, preds)
    return {
        "all_steps": metrics(all_pairs),
        "excluding_ambiguous": metrics([(g, p) for g, p in all_pairs if g != "ambiguous"]),
        "recall_by_position": recall_by_position(gold_items, preds),
    }


def _pct(x):
    return f"{100 * x:.1f}%"


def to_markdown(result):
    m = result["all_steps"]
    x = result["excluding_ambiguous"]
    lines = [
        f"Steps scored: {m['steps']}. Accuracy: {_pct(m['accuracy'])}. "
        f"Macro-F1: {m['macro_f1']:.3f}. "
        f"Excluding ambiguous gold steps: accuracy {_pct(x['accuracy'])}, macro-F1 {x['macro_f1']:.3f}.",
        "",
        "| Label | Precision | Recall | F1 | Support |",
        "|---|---:|---:|---:|---:|",
    ]
    for lab in LABELS:
        r = m["per_label"][lab]
        lines.append(f"| {lab} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1']:.3f} | {r['support']} |")
    d = m["error_detection"]
    lines += [
        "",
        f"Error detection (any non-correct label): precision {d['precision']:.3f}, "
        f"recall {d['recall']:.3f}, F1 {d['f1']:.3f}.",
        "",
        "Confusion matrix (rows: gold, columns: predicted):",
        "",
        "| gold \\ predicted | C | PE | KG | AM | missing |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for g in LABELS:
        row = m["confusion"][g]
        lines.append(f"| {SHORT[g]} | " + " | ".join(str(row[c]) for c in ["C", "PE", "KG", "AM", "missing"]) + " |")
    pk = m["pe_vs_kg"]
    lines += [
        "",
        "Process error vs knowledge gap:",
        "",
        "| | Count | Rate |",
        "|---|---:|---:|",
        f"| Gold process_error predicted knowledge_gap | {pk['pe_predicted_as_kg']} | {_pct(pk['pe_as_kg_rate'])} of gold PE |",
        f"| Gold knowledge_gap predicted process_error | {pk['kg_predicted_as_pe']} | {_pct(pk['kg_as_pe_rate'])} of gold KG |",
        f"| Type accuracy where gold and prediction are both PE or KG | {pk['steps_typed']} steps | {_pct(pk['type_accuracy'])} |",
        "",
        "Recall by where the step sits in the working (hits / gold steps):",
        "",
        "| Label | First step | Middle step | Last step | Only step |",
        "|---|---:|---:|---:|---:|",
    ]
    for lab, row in result["recall_by_position"].items():
        cells = [f"{row[p]['hits']}/{row[p]['support']}" if row[p]["support"] else "-" for p in POSITIONS]
        lines.append(f"| {lab} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Score step-label predictions.")
    parser.add_argument("--pred", required=True, help="predictions JSONL")
    parser.add_argument("--gold", default=str(ROOT / "data" / "items.jsonl"))
    parser.add_argument("--json", action="store_true", help="print JSON instead of tables")
    args = parser.parse_args(argv)

    gold = load_jsonl(args.gold)
    preds = load_jsonl(args.pred)
    problems = check_predictions(preds, gold)
    if problems:
        for p in problems:
            print(p, file=sys.stderr)
        print(f"{len(problems)} problem(s) in {args.pred}", file=sys.stderr)
        return 1
    result = evaluate(gold, preds)
    print(json.dumps(result, indent=2) if args.json else to_markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
