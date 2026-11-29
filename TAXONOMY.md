# Step labels: correct, process error, knowledge gap, ambiguous

This document defines the four labels used in this benchmark and gives a
procedure for applying them. The dataset is GCSE maths, but the definitions
are written to work for any subject where students show written working that
is marked against criteria.

## Terms

- **Step**: one unit of a student's written working, usually one line. Each
  step gets exactly one label.
- **Criterion**: one credit point in a mark scheme, such as a method mark
  (M1), an accuracy mark (A1) or an independent mark (B1).
- **Error step**: a step that is not labelled `correct`.
- **Follow-through**: carrying an earlier wrong value forward correctly.

## The four labels

### `correct`

The step is valid, given the question and the student's own earlier steps.

This includes:

- a step that correctly carries forward an earlier mistake (follow-through).
  The mistake is labelled once, where it happened, and not again on every
  step that inherits it;
- a valid step by a method the mark scheme does not list. It may earn no
  marks, but it is not an error;
- a step that skips some working but is still right.

A step is judged on what is written, not on whether it earns a mark.

"Valid" means valid as a step towards the answer, read in the role the
student gives it. A calculation that is true as arithmetic but applies a
wrong method (for example 12 × 7 = 84 written as the area of a triangle with
base 12 and height 7) is not `correct`: it is where the error happened. See
"True arithmetic, wrong method" under hard cases.

### `process_error`

The step is wrong, and the working shows that the student has the knowledge
the step needs. The method or idea is right, but carrying it out went wrong.

Typical process errors:

- an arithmetic slip inside an otherwise correct operation;
- a sign lost or gained in one place, when the student handles the same kind
  of sign correctly elsewhere;
- a number copied wrongly from the question, or from the student's own
  earlier step;
- a term dropped while rewriting an expression;
- rounding an intermediate value too early.

**Short test:** if the student were asked to check this step, would they very
likely find and fix the error without being taught anything new?

### `knowledge_gap`

The step is wrong, and the error comes from a missing or mistaken idea. The
student is applying a wrong rule, using a method that does not do what they
need, or missing the structure the method requires.

Typical knowledge gaps:

- applying a rule that does not exist, such as adding the tops and bottoms of
  two fractions;
- using a method that cannot reach the answer, such as finding a percentage
  of the new amount to undo a percentage change;
- confusing two related ideas, such as area and perimeter, or radius and
  diameter used as if they were the same;
- missing a part of the method entirely, such as multiplying only the first
  and last terms when expanding two brackets.

**Short test:** to fix this, would the student need to be taught or
re-taught something?

### `ambiguous`

The step is wrong, but the written evidence supports both readings about
equally: it could be a slip by a student who knows the idea, or the result of
a wrong idea, and nothing else in the working decides between them.

`ambiguous` is a positive judgement about the evidence, not a way of avoiding
a hard decision. Use it only when:

1. you can state a plausible process error reading **and** a plausible
   knowledge gap reading of the same written step; and
2. you have looked at the rest of the working and found nothing that favours
   one reading.

The rationale for an `ambiguous` step must name both readings.

`ambiguous` is not for steps that are unreadable, blank, or not maths. This
dataset contains no such steps. A labeller who is unsure about the maths
itself should check the maths, not reach for `ambiguous`.

## What counts as evidence

Evidence that the student **has** the knowledge (pointing to
`process_error`):

- the same skill is done correctly elsewhere in the working;
- the step has the right structure for the method, with one local fault,
  such as a single wrong number or sign;
- the wrong value is a recognisable copying change of a number in the
  question (a digit changed, two digits swapped, a decimal point moved).

Evidence that the student **lacks** the knowledge (pointing to
`knowledge_gap`):

- the method used cannot reach the answer, and is not a lapse in a right
  method (for example, taking a percentage of the new amount to undo a
  percentage change);
- the student writes out the wrong rule or structure deliberately, so it
  cannot be a lapse (for example, brackets placed to show that only part of
  a formula is divided);
- the step is missing the structure the method needs, rather than having the
  structure with a fault in it;
- the same error appears in separate, independent steps (see the heuristic
  below).

### How much evidence each label needs

- **A local fault is a slip by default.** A single wrong sign, number, digit
  or copied value inside an otherwise right structure is a `process_error`,
  even when it is the only instance and even when it is a common mistake,
  unless the working gives positive evidence of a wrong idea.
- **Competence elsewhere counts.** If the student does the same or a closely
  related manipulation correctly elsewhere in the working, that favours
  `process_error`, even for an error that matches a known misconception.
- **A knowledge gap needs positive evidence**, of one of the kinds listed
  above. Matching a well known misconception is not enough on its own.
- **A misconception-shaped error with no evidence either way is
  `ambiguous`.** When an error is what a known wrong idea would give, but a
  lapse in the right method would give it too, and nothing in the working
  separates them, label it `ambiguous`. Deciding it would need another
  question that tests the same idea.

How common a misconception is can make you suspect it, but the label rests on
what is written. Label what the working shows, not what you know or assume
about the student.

### A heuristic for repeated errors

The same error appearing in separate, independent steps is strong evidence
of a knowledge gap rather than a slip. If a student writes (−4)² = −16 in one
part and (−3)² = −9 in another, a consistent belief is a better explanation
than two separate slips.

This is evidence, not proof. Two slips of the same kind can happen, and the
other evidence in the working still counts.

Repetition is still a slip when it is one error carried forward. A student
who copies 47 from the question as 74, and then uses 74 in three later steps,
has made one process error. The later steps are not independent: they
inherit the copied value, and if they use it correctly they are labelled
`correct`.

## Decision procedure

Work through the steps in order. For each step:

1. **Is the step valid, given the question and the student's own earlier
   steps?** Check it against what the student actually wrote before it, not
   against the correct working. If it is valid, label it `correct` and go to
   the next step. A valid step by another method is `correct`.
2. **Find the criterion.** Decide which mark scheme criterion the step is
   working towards, or which mark it costs. Every error step must name one.
3. **Look at the structure of the step.** Imagine the step with the smallest
   possible change that would make it right.
   - If that change is local (one number, one sign, one digit, one dropped
     term) and the method around it is right, the step leans towards
     `process_error`.
   - If the fix needs a different method, rule or idea, the step leans
     towards `knowledge_gap`.
4. **Look at the rest of the working for evidence** (see above). Does the
   student do this skill correctly elsewhere? Does the error repeat in an
   independent step? Does it match a known wrong rule?
5. **Decide**, using "How much evidence each label needs" above.
   - A local fault, or evidence of a slip in a known method:
     `process_error`.
   - Positive evidence of a missing or wrong idea: `knowledge_gap`.
   - The error is what a wrong idea would give, a lapse would give it too,
     and nothing in the working separates them: `ambiguous`.
6. **Write a one-line rationale** that says what is wrong and why it is that
   label. For `ambiguous`, name both readings.

If one step contains two different errors, label it by the one that shows a
knowledge gap, if either does, and mention the other in the rationale.

## Worked examples

### 1. A process error, then follow-through

*Expand and simplify (x + 5)(x − 3).*

| Step | Student wrote | Label | Rationale |
|---|---|---|---|
| 1 | x² − 3x − 5x − 15 | `process_error` | All four products are formed, so the method is known; +5x is written as −5x. |
| 2 | x² − 8x − 15 | `correct` | Collects step 1 correctly. |

Step 2 is wrong as an answer to the question, but it follows correctly from
step 1. The single error is labelled once, at step 1.

### 2. A knowledge gap

*Expand and simplify (x + 5)(x − 3).*

| Step | Student wrote | Label | Rationale |
|---|---|---|---|
| 1 | x² − 15 | `knowledge_gap` | Only the first and last terms are multiplied; both cross terms are missing, so the student does not yet multiply every term by every term. |

### 3. A knowledge gap in a percentage question

*A price falls by 20% to £64. Work out the original price.*

| Step | Student wrote | Label | Rationale |
|---|---|---|---|
| 1 | 20% of 64 = 12.80 | `knowledge_gap` | Takes 20% of the new price; the 20% is a share of the original, so the method cannot work. |
| 2 | 64 + 12.80 = 76.80 | `correct` | Adds correctly, following on from step 1. |

### 4. An ambiguous step

*Solve x² − x − 12 = 0.*

| Step | Student wrote | Label | Rationale |
|---|---|---|---|
| 1 | (x − 4)(x + 3) = 0 | `correct` | Correct factorisation. |
| 2 | x = −4 or x = 3 | `ambiguous` | Both signs are reversed. It could be a slip by a student who knows to set each bracket to zero, or a belief that roots are read straight off the brackets; nothing else in the working shows which. |

This is not a single local fault: both signs are reversed together, in the
pattern a wrong rule gives. A single wrong sign in one root (x = 4 or
x = 3) would be a `process_error`. To decide the ambiguous case, a teacher
would need another question that tests the same idea.

### 5. Evidence from elsewhere in the working decides

*Work out the value of 2a² − b² when a = −3 and b = −2.*

| Step | Student wrote | Label | Rationale |
|---|---|---|---|
| 1 | 2 × (−3)² = 18 | `correct` | Squares −3 correctly to 9 and doubles it. |
| 2 | (−2)² = −4 | `process_error` | Step 1 shows the student knows a negative number squared is positive, so this sign is a slip. |
| 3 | 18 − (−4) = 22 | `correct` | Follows correctly from step 2. |

On its own, (−2)² = −4 could be a slip or a belief that a negative squared
stays negative. Step 1 settles it. If step 1 had been 2 × (−3)² = −18, the
same error would appear in two independent steps, and step 2 would be a
`knowledge_gap`.

### 6. The same misconception, once and twice

These two pairs from the dataset show the evidence standard at work. In each
pair the misconception is the same. Seen once, with nothing else in the
working to decide it, the step is `ambiguous`. Seen in two independent
calculations, it is a `knowledge_gap`.

**Triangle area without the half** (items 16 and 181).

*Item 16: a triangle has base 12 cm and perpendicular height 7 cm. Work out
its area.*

| Step | Student wrote | Label | Rationale |
|---|---|---|---|
| 1 | 12 × 7 = 84 | `ambiguous` | The half is missing. It could be a forgotten half by a student who knows the formula, or a belief that a triangle's area is base × height; nothing else shows which. |
| 2 | Area = 84 cm² | `correct` | Follow-through. |

*Item 181: a shape is made from two triangles, P (base 8 cm, height 5 cm) and
Q (base 6 cm, height 9 cm). Work out its total area.*

| Step | Student wrote | Label | Rationale |
|---|---|---|---|
| 1 | Triangle P: 8 × 5 = 40 | `knowledge_gap` | The half is missing, and step 2 repeats it for an independent triangle, so a consistent belief is the better explanation. |
| 2 | Triangle Q: 6 × 9 = 54 | `knowledge_gap` | The same missing half, in an independent calculation. |
| 3 | Total = 40 + 54 = 94 cm² | `correct` | Follow-through. |

**Adding squares to find a shorter side** (items 17 and 182).

*Item 17: a right-angled triangle has hypotenuse 13 cm and another side 5 cm.
Find the third side.*

| Step | Student wrote | Label | Rationale |
|---|---|---|---|
| 1 | 13² + 5² = c² | `ambiguous` | It could be a lapse into the familiar a² + b² = c², or not knowing when to subtract; nothing else shows which. |
| 2–4 | 169 + 25 = 194, so c = 13.9 cm | `correct` | Follow-through. |

*Item 182: rectangle A has diagonal 10 cm and width 6 cm; rectangle B has
diagonal 17 cm and width 8 cm. Find each length.*

| Step | Student wrote | Label | Rationale |
|---|---|---|---|
| 1 | 10² + 6² = 136 | `knowledge_gap` | Adds the squares when the diagonal is the hypotenuse, and step 3 does the same for an independent rectangle. |
| 2 | √136 = 11.7 cm | `correct` | Follow-through. |
| 3 | 17² + 8² = 353 | `knowledge_gap` | The same error, in an independent calculation. |
| 4 | √353 = 18.8 cm | `correct` | Follow-through. |

In both pairs, nothing about the single step itself changes. What changes is
the evidence around it.

## Hard cases

### A slip that makes the rest of the question easier

A student asked to solve x² + 3x − 11 = 0, giving answers to 2 decimal
places, copies it as x² + 3x − 10 = 0. That version factorises as
(x + 5)(x − 2), so the student never needs the quadratic formula.

Label the copying error `process_error`. Label the later steps on their own
merits against the student's own version: if they are valid, they are
`correct`, even though they are easier than the real question. The labels
describe what went wrong, not how much the error helped or hurt.

### True arithmetic, wrong method

A step can be true as a calculation and still be the error. "20% of 64 =
12.80" is true, but if the question needs 20% of the original price and 64
is the new price, this is the step where the wrong method is used. Label it
by what it does towards the answer, not by whether the arithmetic is right.
Later steps that correctly continue the wrong method are `correct`
(follow-through).

Compare a step that is true **and** valid but does not help. Subtracting two
simultaneous equations so that neither unknown cancels gives a true
equation that follows from the question. Nothing wrong has been claimed
about the problem, so the step is `correct`, with no criterion.

### A correct answer reached through invalid working

A step that states something false is an error step, even if the final
answer is right. A student asked to increase £30 by 20% who writes
"30 + 20 = 36" has the right answer, but the step is false as written: it
adds 20 as if it were £20 and then states the right total. It is an error
step, labelled by the usual procedure, and never `correct`.

The same applies when two errors cancel. Each wrong step is labelled; the
final step is `correct` only if it is valid given the question and the
student's earlier steps. A final step that is valid from an earlier right
step, but not from a wrong step just before it, is `correct`: the student
has, in effect, corrected the error without saying so.

### A missing step

Labels apply only to what is written. A missing step gets no label.

- If the student jumps straight to a right result, the step is `correct`.
  Whether the jump loses marks on a "show that" question is a marking
  question, not a labelling one.
- If the student jumps to a wrong result, label the written step. Ask what
  the skipped working most plausibly was. If you cannot tell whether the
  error happened in a skipped calculation (a slip) or in the choice of
  method (a gap), the step is often `ambiguous`.

### An answer only

If the student writes only a final answer, that is one step. A right answer
is `correct`. A wrong answer is labelled by the usual procedure; with no
working there is often too little evidence, and `ambiguous` is common.
Where the wrong answer is exactly what a well known wrong rule gives, and
almost nothing else would give it, `knowledge_gap` is justified.

### A slip the student corrects

If a student writes a wrong step and then a corrected version of it, label
the wrong step as usual (usually `process_error`, since the student found
it) and the corrected step `correct`.

### A number copied wrongly

A number copied wrongly from the question, or from the student's own earlier
step, is a `process_error`. A number the student worked out themselves on an
earlier step is not a copying error, even if it is wrong. Look for the
earlier step where it went wrong instead.

### A valid method that is not in the mark scheme

A true step by another method is `correct`. Set its criterion to the one it
works towards, or leave it empty if it does not match any criterion. It may
earn no marks; that is a marking question.

### Wrong notation, right reasoning

A running calculation such as 8 + 4 = 12 × 3 = 36 is false as written but
the reasoning is clear. Label the reasoning. In this dataset such steps are
labelled `correct`, and the rationale notes the notation. Where the notation
changes the meaning (for example, a missing bracket that changes the order
of operations and the value), label the step by the usual procedure.

### Stopping too early

If a student works out an intermediate value and gives it as the final
answer (for example, the increase instead of the new price), the final step
is wrong as a statement of the answer. Decide as usual: a student who shows
they know the goal elsewhere has probably slipped; one whose working treats
the intermediate value as the goal may not know what the question asks for.
Often the evidence does not decide, and the step is `ambiguous`.

## Beyond maths

The same procedure applies wherever working is marked against criteria.

- **Chemistry.** Working out the relative formula mass of CaCO₃ as
  40 + 12 + 16 = 68 misses that there are three oxygen atoms. If the student
  correctly writes 2 × 1 for the hydrogen in H₂O elsewhere, the subscripts
  are understood and this is a `process_error`; if they ignore subscripts
  throughout, it is a `knowledge_gap`.
- **Physics.** Using 2.5 km as 2500 m but 40 minutes as 0.4 hours is a
  process error in one place and a knowledge gap (minutes are not
  hundredths of an hour) in the other.

## Summary

| Label | The step is | Fix needs |
|---|---|---|
| `correct` | valid, given the question and earlier steps | nothing |
| `process_error` | wrong, from a fault in carrying out a known method | checking |
| `knowledge_gap` | wrong, from a missing or mistaken idea | teaching |
| `ambiguous` | wrong, and the evidence supports both readings equally | more evidence |
