# setura-open: telling slips from knowledge gaps in students' working

> **Status: v0 preview.** Items were drafted and labelled by an AI assistant (Claude) to Resseti's standard. Human review by Resseti and a maths teacher is in progress, so some labels may change. If you think a step is mislabelled, please [open an issue](../../issues): that's exactly the feedback this release is for.

A small, open benchmark for one question about a student's written working:
when a step is wrong, is it a **process error** (the student knows the method
but slipped carrying it out) or a **knowledge gap** (the idea itself isn't
understood)?

It contains 182 synthetic GCSE maths items. Each has a question, a mark
scheme with M1/A1/B1 criteria, one student's step-by-step working, and a
label, criterion and rationale for every step. It also has a definition of
the labels, a deliberately simple baseline, an evaluation script and label
quality checks. Everything runs on the Python standard library (plus pytest
for the tests).

The benchmark was created by [Resseti](https://setura.app), the team behind
Setura, and uses the same labelling approach. It is not Setura's system or
Setura's data: every question, mark scheme and piece of working here was
written for this benchmark.

## Why the distinction matters

Both kinds of mistake can cost the same mark, but they need different
responses. A student who slipped needs to check their work. A student with a
knowledge gap needs to be taught something. If a marking tool, a teacher's
spreadsheet or a model gets this wrong, students get re-taught things they
know, or the real gap goes unnoticed because it was put down to carelessness.

The two are easy to confuse because they can produce exactly the same
written step. Telling them apart means reading the rest of the working for
evidence, and sometimes admitting the evidence doesn't decide. This
benchmark makes that judgement concrete and measurable, step by step.

## The labels

| Label | The step is | Fix needs |
|---|---|---|
| `correct` | valid, given the question and the student's own earlier steps (including follow-through from an earlier mistake) | nothing |
| `process_error` | wrong, from a fault in carrying out a method the student knows | checking |
| `knowledge_gap` | wrong, from a missing or mistaken idea, with positive evidence in the working | teaching |
| `ambiguous` | wrong, and the working supports both readings about equally | more evidence |

[TAXONOMY.md](TAXONOMY.md) has the full definitions, a decision procedure a
teacher can follow, worked examples and a section on hard cases (a slip that
makes the question easier, a right answer from invalid working, a missing
step, and others). The definitions are written to work for subjects other
than maths.

## What's here

| Path | What it is |
|---|---|
| [TAXONOMY.md](TAXONOMY.md) | Label definitions and the labelling procedure |
| [data/items.jsonl](data/items.jsonl) | The 182 items, one JSON object per line |
| [data/answer_checks.json](data/answer_checks.json) | An independent computation of every item's answer, used by the arithmetic check |
| [data/misconceptions.json](data/misconceptions.json) | Categories of error that steps can be tagged with |
| [schema/question.schema.json](schema/question.schema.json) | JSON Schema for a question and its mark scheme |
| [schema/item.schema.json](schema/item.schema.json) | JSON Schema for a benchmark item (question, working, labels) |
| [schema/predictions.schema.json](schema/predictions.schema.json) | JSON Schema for one line of a predictions file |
| [baseline/](baseline/) | The rule-based baseline and its predictions |
| [eval/evaluate.py](eval/evaluate.py) | Scores a predictions file |
| [tools/validate.py](tools/validate.py) | Checks questions, items and the whole dataset |
| [tools/check_arithmetic.py](tools/check_arithmetic.py) | Recomputes the arithmetic in correct steps and every final answer |
| [tools/export_review_sample.py](tools/export_review_sample.py) | Writes a random sample to CSV for a teacher to check |
| [review/sample.csv](review/sample.csv) | That sample: 30 items, ready for review |
| [tests/](tests/) | Schema, consistency, arithmetic, evaluation and baseline tests |
| [DATASHEET.md](DATASHEET.md) | How the data was made, and what it is and isn't suitable for |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to report a mislabelled step or submit results |

## Quick start

Python 3.9 or later. No packages are needed except pytest for the tests.

```
python tools/validate.py                              # check the dataset
python tools/check_arithmetic.py --list               # recompute the arithmetic
python baseline/baseline.py                           # write baseline/predictions.jsonl
python eval/evaluate.py --pred baseline/predictions.jsonl
python -m pytest -q                                   # run all the checks
```

To score your own system, write one line per item in this format and run
`python eval/evaluate.py --pred your_predictions.jsonl`:

```json
{"item_id": "item-0001", "steps": [{"index": 1, "label": "correct"}, {"index": 2, "label": "process_error"}]}
```

Every step of every item is scored. A missing step counts as wrong. Add
`--json` for machine-readable output.

## Data format

Each line of `data/items.jsonl` is one item. Abridged:

```json
{
  "schema_version": "1.0",
  "item_id": "item-0007",
  "strand": "algebra",
  "tier": "foundation",
  "difficulty": "medium",
  "question": {
    "schema_version": "1.0",
    "question_id": "gm-0007",
    "tags": ["subject:maths", "level:gcse", "tier:foundation", "strand:algebra", "calculator:no"],
    "topic": "expanding_brackets",
    "question_text": "Expand and simplify 3(2x + 5) - 4(x - 2).",
    "answer": "2x + 23",
    "answer_kind": "expression",
    "total_marks": 2,
    "calculator": false,
    "working_required": false,
    "paths": [{
      "path_id": "main",
      "label": "Standard method",
      "criteria": [
        {"id": "M1", "code": "M1", "type": "M", "marks": 1, "depends_on": [],
         "description": "Expands both brackets, with at most one sign error: 6x + 15 and -4x + 8"},
        {"id": "A1", "code": "A1", "type": "A", "marks": 1, "depends_on": ["M1"],
         "description": "Correct answer: 2x + 23", "accuracy": "cao"}
      ]
    }]
  },
  "path_id": "main",
  "working": [
    {"index": 1, "text": "6x + 15 - 4x - 8", "label": "process_error", "criterion": "A1",
     "misconception": "expand.negative_outside_bracket",
     "rationale": "Every product is formed and -4 × x is right, so the method is known; one local sign fault, -4 × -2 written as -8 instead of +8."},
    {"index": 2, "text": "2x + 7", "label": "correct", "criterion": "A1",
     "misconception": null, "rationale": "Collects like terms from step 1 correctly."}
  ]
}
```

**The question and mark scheme** (`question`) has no benchmark-specific
fields. A question can have several `paths`, each a complete way to earn the
marks. Each path is a list of `criteria`:

- `code` is the mark-scheme code (M1, A1, B1, M2, ...). `type` is M (method),
  A (accuracy) or B (independent).
- `id` is unique within the path. It is usually the same as the code, with a
  suffix (`M1.b`) when a path has two criteria with the same code.
- `depends_on` lists the criteria that must be earned first. For example, an
  A1 that depends on an M1.
- `accuracy` (`cao`, `oe`, `2dp`, `awrt 5.60`, ...) and `follow_through` are
  optional.

The validator checks that a criterion's code matches its type, that
dependencies exist and don't form a loop, and that each path's marks add up to
`total_marks`.

**The benchmark part** adds:

- `strand`, `tier` and `difficulty`;
- `path_id`, the path the working follows, or `null` if it follows none;
- `working`, one entry per step, each with:
  - `label`;
  - `criterion`, the id of the criterion the step works towards or costs. It is
    required for every label except `correct`;
  - an optional `misconception` category;
  - a one-line `rationale`.

Working is written in plain text: `^` for powers, `sqrt()` for square roots,
`×` and `÷` for multiplication and division.

The question and mark-scheme format used here will be published as a
standalone open spec in
[setura-schema](https://github.com/Resseti-Ltd/setura-schema) (in progress).

## The dataset at a glance

<!-- label-counts:start -->
182 items, 584 steps.

| Label | Steps | Share |
|---|---:|---:|
| `correct` | 458 | 78.4% |
| `process_error` | 52 | 8.9% |
| `knowledge_gap` | 52 | 8.9% |
| `ambiguous` | 22 | 3.8% |
| total | 584 | 100% |
<!-- label-counts:end -->

60 items are fully correct, 118 have one error step and 4 have two. Of the
126 error steps, 122 are tagged with a misconception category. 26 of those
are plain slips: arithmetic, copying or a dropped sign. The rest are specific,
common misconceptions, such as:

- sign errors when expanding brackets;
- undoing a percentage change with the same percentage;
- adding numerators and denominators.

**Where errors fall.** Error steps are spread across the working, so a system
can't score well by guessing a position. Each error label is split roughly
equally between the first step, a middle step and the last step of its item.
A few answer-only items are counted separately.

<!-- positions:start -->
| Label | First step | Middle step | Last step | Only step |
|---|---:|---:|---:|---:|
| `process_error` | 17 | 18 | 17 | 0 |
| `knowledge_gap` | 17 | 17 | 16 | 2 |
| `ambiguous` | 7 | 7 | 7 | 1 |
<!-- positions:end -->

The tests keep each share between 25% and 42%, so the balance can't drift as
items are added or changed. Working is 1 to 7 steps long: 4.0 steps on
average for Higher items and 2.4 for Foundation.

| Strand | Foundation | Higher | Total |
|---|---:|---:|---:|
| Number | 17 | 15 | 32 |
| Ratio and proportion | 6 | 2 | 8 |
| Algebra | 28 | 37 | 65 |
| Geometry and measures | 20 | 26 | 46 |
| Probability | 6 | 6 | 12 |
| Statistics | 15 | 4 | 19 |
| **Total** | **92** | **90** | **182** |

The items cover 47 topics, from fractions and percentages to the quadratic
formula, the cosine rule and similar solids.

## Baseline results

The [baseline](baseline/README.md) uses three transparent rules:

1. False arithmetic is a process error.
2. If the final answer is right, the rest is correct.
3. Otherwise, the first step is a knowledge gap.

It is there to be beaten.

<!-- baseline-results:start -->
Steps scored: 584. Accuracy: 71.4%. Macro-F1: 0.362. Excluding ambiguous gold steps: accuracy 74.2%, macro-F1 0.491.

| Label | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| correct | 0.835 | 0.843 | 0.839 | 458 |
| process_error | 0.812 | 0.250 | 0.382 | 52 |
| knowledge_gap | 0.170 | 0.346 | 0.228 | 52 |
| ambiguous | 0.000 | 0.000 | 0.000 | 22 |

Error detection (any non-correct label): precision 0.410, recall 0.397, F1 0.403.

Confusion matrix (rows: gold, columns: predicted):

| gold \ predicted | C | PE | KG | AM | missing |
|---|---:|---:|---:|---:|---:|
| C | 386 | 1 | 71 | 0 | 0 |
| PE | 30 | 13 | 9 | 0 | 0 |
| KG | 32 | 2 | 18 | 0 | 0 |
| AM | 14 | 0 | 8 | 0 | 0 |

Process error vs knowledge gap:

| | Count | Rate |
|---|---:|---:|
| Gold process_error predicted knowledge_gap | 9 | 17.3% of gold PE |
| Gold knowledge_gap predicted process_error | 2 | 3.8% of gold KG |
| Type accuracy where gold and prediction are both PE or KG | 42 steps | 73.8% |

Recall by where the step sits in the working (hits / gold steps):

| Label | First step | Middle step | Last step | Only step |
|---|---:|---:|---:|---:|
| process_error | 7/17 | 3/18 | 3/17 | - |
| knowledge_gap | 16/17 | 0/17 | 0/16 | 2/2 |
| ambiguous | 0/7 | 0/7 | 0/7 | 0/1 |
<!-- baseline-results:end -->

For reference, labelling every step `correct` gives 78.4% accuracy and a
macro-F1 of 0.220. The baseline is below that on accuracy, which is why
accuracy alone is not a useful measure on this data. The numbers to watch are:

- the per-label F1 scores;
- the process error versus knowledge gap table;
- recall by position.

All of the baseline's knowledge-gap hits come from first or only steps,
because its rule 3 only ever labels step 1. With knowledge gaps spread across
the working, that rule can find at most about a third of them. It also
produces many false positives, since the first step is usually correct.

## Arithmetic checks

`python tools/check_arithmetic.py --list` recomputes the maths in the
dataset. CI runs it on every push.

- **Every answer.** Each item's answer is checked against an independent
  computation from the question, stored in `data/answer_checks.json`.
  Depending on the question, the check:
  - substitutes the answer back into the question's equation;
  - compares two expressions at several sample points;
  - tests an inequality's solution across a range of values;
  - or recomputes the value.

  All 182 answers are checked; none are left to a person. The check confirms
  the value, not the form: it can't tell whether a fraction is in its
  simplest form, or an expression fully factorised.
- **Correct steps.** Two kinds of step are checked:
  - every numerical relation in a step labelled `correct` (such as
    `240 - 36 = 204`, `sqrt(51) = 7.14` or `13 < 15.5`) must be true;
  - every algebraic step in one variable must be equivalent to the question
    or to an earlier step, which is the follow-through rule applied
    mechanically.

  227 of the 458 correct steps contain something it can check. The rest are
  written in words, involve several variables, or mix numbers and algebra in
  a way it doesn't read; `--list` names the items with no checkable step.
- **Slips.** Every step tagged as an arithmetic slip must contain a false
  calculation.

## Limitations

Please read these before using the results for anything.

- **Synthetic data.** No real student wrote any of this working. The errors
  are modelled on common misconceptions, but real working is messier: crossed
  out lines, several errors at once, half-finished methods, and steps that
  can't be read.
- **Drafted and labelled by an AI assistant.** Every item was drafted and
  labelled by an AI assistant (Claude) working to Resseti's brief. One
  annotator labelled everything, so there is no inter-annotator agreement
  figure. Human review is in progress (see [DATASHEET.md](DATASHEET.md)).
- **GCSE maths only.** The taxonomy is written to be subject-agnostic, but
  the data is only English GCSE maths, Foundation and Higher tier.
- **Short working.** Items have 1 to 7 steps: 4.0 on average for Higher items
  and 2.4 for Foundation. Almost all have at most one error. This is shorter
  and cleaner than a real exam script.
- **Error positions are balanced by design.** Each error label is spread
  evenly across first, middle and last steps. That stops position from being
  a shortcut, but it is a choice, not a measurement of where real students
  go wrong.
- **A strict standard for `knowledge_gap`.** A step is only labelled a
  knowledge gap when the working gives positive evidence, such as a method
  that can't work, a wrong rule written out, or the same error in independent
  steps. Teachers who would call a classic misconception a gap on sight will
  disagree with some `ambiguous` and `process_error` labels. TAXONOMY.md
  explains the standard.
- **Small.** 584 steps is enough to see large differences between systems,
  not small ones. 22 `ambiguous` steps in particular is too few to measure
  that label reliably.
- **Text only.** There are no diagrams, graphs or handwriting.

## Licences

- **Code** (everything in `baseline/`, `eval/`, `tools/`, `tests/` and
  `.github/`) is under the [MIT licence](LICENSE).
- **Data and documentation** (everything in `data/`, `schema/` and
  `review/`, and the Markdown files) are under
  [Creative Commons Attribution 4.0](LICENSE-DATA.md) (CC BY 4.0). LICENSE-DATA.md contains the
  official legal code.

The split lets you use the code in any project, while asking anyone who
reuses or adapts the data or taxonomy to credit the source.

## Contributing

If you think a step is mislabelled, or you want to submit results, see
[CONTRIBUTING.md](CONTRIBUTING.md).
