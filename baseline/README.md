# Rule-based baseline

This baseline is here to be beaten. It is deliberately simple, so that its
score shows how far you can get without understanding the working at all.

## How it works

For each item it reads only the student's steps and the question's `answer`
field. It does not look at the mark scheme, the topic, the misconception
categories or the gold labels. It applies three rules in order:

1. **Arithmetic check.** If a step contains an equation where both sides are
   purely numerical (digits, `+ - × ÷ ^`, brackets and `sqrt`) and the two
   sides are not equal, the step is labelled `process_error`. A right-hand
   side written to *d* decimal places may be out by up to 10^-*d*, so rounded
   and truncated values are accepted.
2. **Answer check.** If every number in the correct answer appears in the
   last step, the answer is taken as reached, and every step not caught by
   rule 1 is labelled `correct`.
3. **Fallback.** If the answer was not reached and rule 1 found nothing, the
   first step is labelled `knowledge_gap` and the others `correct`.

It never predicts `ambiguous`.

Run it with:

```
python baseline/baseline.py
python eval/evaluate.py --pred baseline/predictions.jsonl
```

## Known weaknesses

These are deliberate. Each one is something a better system should handle.

- **It only finds arithmetic process errors.** Sign slips in algebra, copying
  errors, dropped terms and rounding too early are invisible to it unless they
  produce a false numerical equation.
- **Any wrong method becomes `knowledge_gap`, at step 1.** It has no idea where
  the error is. Error steps in this dataset are spread evenly across first,
  middle and last steps, so this rule can find at most about a third of the
  knowledge gaps (the first-step ones and the answer-only items). It finds no
  middle or last-step knowledge gaps at all, which the "recall by position"
  table in the evaluation output shows. Because the first step is usually
  correct, the rule also produces many false knowledge gaps.
- **It never says `ambiguous`**, so it gets no credit for recognising when the
  evidence does not decide.
- **It reads working literally.** A running calculation such as
  `12 + 15 + 21 = 48 ÷ 3 = 16` is labelled a process error, although the
  reasoning is right. Steps with units, words or letters in them are not
  checked at all.
- **The answer check is a bag of numbers.** It can be fooled by a last step
  that contains the right numbers in the wrong places, and it misses correct
  answers written in a different but equivalent form (0.5 for 1/2).
- **It never uses the mark scheme**, so it cannot tell a valid alternative
  method from a wrong one, or say which criterion a step relates to.
- **Follow-through is accidental.** Steps after an error are labelled
  `correct` because that is the default, not because the baseline checks that
  they follow from the earlier step.

## Results

The current results are in the main [README](../README.md#baseline-results).
An "every step is correct" guess scores higher accuracy than this baseline,
because more than three quarters of all steps are correct. Accuracy alone is not a
useful measure here; look at the per-label F1 and the process error versus
knowledge gap table.
