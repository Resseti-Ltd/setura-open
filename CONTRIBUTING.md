# Contributing

Thank you for looking closely. A benchmark like this is only as good as its
labels, and reports of mistakes are the most useful contribution there is.

## Reporting a mislabelled step

Open an issue with the
[mislabelled step template](../../issues/new?template=mislabelled-step.md)
(it's also in `.github/ISSUE_TEMPLATE/mislabelled-step.md`). If you'd rather
not use the template, title the issue `Label: item-0000 step N` and include:

1. the `item_id` and the step `index`;
2. the current label and the label you think it should have;
3. why, with reference to [TAXONOMY.md](TAXONOMY.md). Say which evidence in
   the working points the other way, or which part of the procedure you think
   was misapplied;
4. if you are a teacher, how you would label it in your own marking, and
   whether you think the taxonomy itself should change.

You can also report:

- a mistake in the maths: a wrong answer, a wrong mark scheme, or arithmetic
  in a "correct" step that is actually wrong;
- a rationale that doesn't match its label;
- a question that is unclear or could be read two ways;
- anything that looks like it was taken from a real exam paper. We wrote
  every question from scratch and want to know if one is too close to an
  existing paper.

If you spot-checked review/sample.csv, you can attach the filled-in file
instead. The `reviewer_agrees`, `reviewer_label` and `reviewer_notes` columns
are there for that.

### What happens next

A maintainer checks the report against the taxonomy. If the label changes,
the same pull request updates:

- the step's label and rationale;
- the label counts and position table in README.md (the tests fail if the
  counts don't match);
- the baseline predictions and the results table in README.md, if they change.

The pull request description records why the label changed. If the report
shows the taxonomy is unclear, we change TAXONOMY.md too, and re-check every
item the change could affect.

## Submitting results

1. Write predictions in the format in the README
   ([schema/predictions.schema.json](schema/predictions.schema.json)): one
   line per item, with a label for every step.
2. Score them:

   ```
   python eval/evaluate.py --pred your_predictions.jsonl
   ```

3. Open an issue titled `Results: <system name>` with:
   - the full output of the evaluation script;
   - a short description of the system (rules, model, prompt approach, and so
     on);
   - what the system was given as input: the question, the mark scheme, the
     working, the misconception categories, or any combination;
   - whether anything about the system was tuned or chosen using this
     dataset's labels or rationales. That is allowed, but say so, since there
     is no held-out test set;
   - a link to code or predictions, if you can share them.

We may add results to the README. We won't add results we can't reproduce
from the predictions file.

## Contributing code or data

- Code must use only the Python standard library, plus pytest for tests.
- Run `python -m pytest -q` before opening a pull request. CI runs the same
  tests, plus the baseline and evaluation, on every push.
- New items must be written from scratch. Never use questions or mark schemes
  from an exam board or past paper, real student work, or close paraphrases
  of either.
- Label new items by the procedure in TAXONOMY.md, and give every step a
  rationale.
- Add an independent check of each new item's answer to
  `data/answer_checks.json`, and make sure `python tools/check_arithmetic.py`
  passes.
- Keep error steps spread across first, middle and last steps; the tests
  check the balance.
- Write in plain language with UK spelling.
