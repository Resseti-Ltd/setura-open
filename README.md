# setura-open

Open tools from [Setura](https://setura.app), the diagnostic engine that maps a student's working to mark-scheme logic and separates process errors from knowledge gaps.

## What will live here

An evaluation harness that scores any step-level classifier on three labels (correct, process error, knowledge gap) and reports a confusion matrix.

A simplified reference diagnoser for a small set of question types, so you can see the idea working end to end. It is deliberately simplified and is not the Setura engine.

A shadow-question generator: same structure, changed numbers, used to check whether a correct answer came from valid working.

## Status

Work in progress. Questions and mark schemes follow [setura-schema](https://github.com/Resseti-Ltd/setura-schema).
