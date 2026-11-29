# Datasheet: setura-open

This datasheet follows the questions in *Datasheets for Datasets* (Gebru et
al.), shortened to those that apply.

## Motivation

**Why was the dataset created?** To make one judgement measurable: when a
step in a student's written working is wrong, is it a process error (a slip in
a method the student knows) or a knowledge gap (a missing or mistaken idea)?
Existing maths datasets usually mark answers or steps right or wrong; few
label *why* a step is wrong, and fewer separate the two.

**Who created it?** Resseti Ltd, the team behind Setura. It uses the same
labelling approach as Setura, but it is not Setura's data, and nothing in it
was taken from Setura's users or from any exam board.

## Composition

**What does an item contain?** A question, a mark scheme with M/A/B
criteria (possibly several alternative paths), one piece of student working
split into steps, and for every step a label, the criterion it relates to, an
optional misconception category, and a one-line rationale. The format is in
the README and `schema/`.

**How many items?** 182 items with 584 steps: 458 `correct`, 52
`process_error`, 52 `knowledge_gap` and 22 `ambiguous`. 92 items are
Foundation tier and 90 Higher. They cover 47 GCSE maths topics across number,
ratio and proportion, algebra, geometry and measures, probability and
statistics.

**Is it a sample of a larger set?** No. Every item was written for this
benchmark.

**Is there a train/test split?** No. All 182 items are meant for evaluation.
The set is too small to train on, and we ask that anyone who tunes a system on
it says so when reporting results.

**Does it contain real people's data?** No. There is no real student work,
handwriting, mock exam script, study data or personal information. The few
first names in questions (for example "Amir and Beth") are invented.

**Does it contain exam board material?** No. No question or mark scheme is
taken or paraphrased from any exam board or past paper. Questions are written
in the general style of GCSE maths, with new numbers and wording. Mark-scheme
codes (M1, A1, B1) and abbreviations (cao, oe) follow common UK marking
conventions.

## How the data was made

**Who wrote the items?** Every item was drafted and labelled by an AI
assistant (Claude) working to Resseti's brief. The brief set out:

- the topics and tiers;
- the label definitions in TAXONOMY.md;
- the misconception categories to draw on;
- a target mix of labels.

**How were the errors chosen?** Most error steps are modelled on common,
documented misconceptions in school maths, such as sign errors when expanding
brackets, taking a percentage of the new amount to reverse a percentage
change, adding numerators and denominators, or using the length scale factor
for an area. The rest are plain slips: arithmetic, copying, or rounding too
early. Each error step names its category from `data/misconceptions.json`.

**How were the labels decided?** By the procedure in TAXONOMY.md. Two points
of the standard shape the label mix:

- A local fault (one sign, number or copied value) inside a correct method is
  a process error, even if it is a common mistake.
- A step is only a knowledge gap when the working gives positive evidence:
  - a method that cannot reach the answer;
  - a wrong rule the student writes out;
  - the same error in separate, independent steps.

  An error that matches a misconception but has no evidence either way is
  `ambiguous`.

The standard was set by checking a first batch of 20 items with Resseti and
correcting the labels where Resseti disagreed. That set the labelling rule; it
was not a review of the dataset. The rule was then written into TAXONOMY.md
and applied to every item. After all items were written, every
item was re-read against the standard.

Items 181 and 182 were added to pair with items 16 and 17. Each pair has the
same misconception: once, with no other evidence (`ambiguous`), and repeated
in an independent calculation (`knowledge_gap`). TAXONOMY.md uses them as
worked examples.

**Where do errors fall in the working?** By design, evenly. A first version
put two thirds of knowledge-gap steps at step 1, which let a
"label the first step" rule score well. The working was then rewritten so
that each error label is split roughly equally between first, middle and
last steps. Writing it this way meant:

- adding correct groundwork before some errors;
- moving some wrong ideas to the final step;
- turning most single-line answers into multi-step working.

Higher working was also lengthened, to an average of 4 steps. The tests keep
each position's share between 25% and 42%.

**What checks were run?** The tests in `tests/` check:

- every item against the schema;
- that every error step names a criterion that exists in the path the working
  follows;
- that rationales are present, and that each `ambiguous` rationale names two
  readings;
- that there are no duplicate items;
- that mark-scheme marks add up and criterion dependencies are valid;
- that the label counts match the README.

`tools/check_arithmetic.py` recomputes the arithmetic mechanically, and CI
runs it on every push.

- **Answers.** Every answer is checked against an independent computation
  from the question (`data/answer_checks.json`). All 182 pass, and none
  needed a manual check. The check confirms values, not form, such as
  simplest form or full factorisation.
- **Correct steps.** Every numerical relation in a correct step must be true,
  and every single-variable algebraic step must follow from the question or
  an earlier step. This covers 227 of the 458 correct steps. The rest are in
  words or are not mechanically readable, and the script lists those items.
- **Slips.** Steps tagged as arithmetic slips must contain a false
  calculation.

The labels themselves cannot be checked this way.

## Human review

**Status: in progress.** This is a v0 preview, released before human review
is finished.

- **Resseti** is reviewing every non-correct step (126 steps).
- **A maths teacher** is spot-checking the 30-item sample in
  `review/sample.csv`.

Some labels may change as a result. Any changes will be made in the open, with
the reason recorded, as described in CONTRIBUTING.md. This section will be
updated with the outcome, including any agreement figures, when the review is
complete.

Until then, treat every label as the judgement of a single annotator (the AI
assistant that drafted the items). Reports of mislabelled steps from readers
are welcome and are part of this review.

## Uses

**Intended uses**

- Comparing systems (rule-based, statistical or language models) on labelling
  steps as correct, process error, knowledge gap or ambiguous.
- Measuring, in particular, how often a system confuses process errors with
  knowledge gaps.
- Testing whether a system can say "the evidence doesn't decide" instead of
  guessing.
- A worked reference for teachers, researchers or tool builders who want to
  label working consistently, alongside TAXONOMY.md.
- A starting format for question and mark-scheme data.

**Uses it is not suitable for**

- **Judging real students.** Nothing here should be used to make decisions
  about any individual student, or to claim a system is ready for classroom
  use. Real working is messier than this data.
- **Estimating real-world error rates.** The label mix was chosen by design.
  It does not reflect how often students make each kind of mistake.
- **Training a production model.** 182 items is too small, and a model
  trained on it would learn this dataset's style rather than students'
  thinking.
- **Measuring marking accuracy.** The mark schemes are there to give each
  step a criterion. The items are not designed to test whether a system gives
  the right number of marks.
- **Subjects other than maths, or other curricula.** The taxonomy may apply,
  but this data does not test it.
- **Handwriting, diagrams or multimodal input.** Everything is plain text.

## Known biases and gaps

- Working is short: 4.0 steps per item on average for Higher and 2.4 for
  Foundation, and only 4 items have more than one error step.
- Error positions were balanced on purpose. This removes a shortcut, but the
  balance does not reflect where real students go wrong.
- Statistics and ratio items are mostly Foundation tier; algebra and geometry
  lean towards Higher.
- Each item has one fixed path through the working. Real students often mix
  methods.
- Students' working is written in tidy, consistent notation.
- One annotator, so the labels carry that annotator's judgement. The standard
  for `knowledge_gap` is deliberately strict, and some teachers will disagree
  with it.

## Distribution and maintenance

The dataset is published on GitHub at Resseti-Ltd/setura-open. Data and
documentation are under CC BY 4.0, and code under MIT.

Report mislabelled steps as described in CONTRIBUTING.md. Corrections are
made in the open, with the reason recorded in the change, and the label
counts in the README are updated in the same change (the tests enforce this).
Item ids are never reused. If an item is removed, its id is retired.
