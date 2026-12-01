# Client Summary: What Does Faithfulness Mean?

## Why it matters
An enterprise knowledge assistant should answer from approved company documents rather than inventing policy details. Faithfulness measures whether the answer is supported by the retrieved context.

## How to interpret the score
A faithfulness score of 0.85 means that, under the evaluator's scoring method, the generated answer is strongly supported by the retrieved evidence. It does not mean that 85% of employees are satisfied, that the answer is 85% likely to be correct, or that the system is error-free.

## Business impact
- Higher faithfulness reduces the risk of unsupported policy statements.
- Source citations help employees verify answers.
- Unanswerable questions should trigger a clear fallback rather than a guess.
- Evaluation should be repeated when documents, prompts or retrieval settings change.

## What we will report
Report the measured RAGAS faithfulness score, evaluation date, dataset size, model/evaluator configuration and examples of failures. The target for this project is greater than 0.85; report the actual measured value, even if the target is not met.

## Important limitation
Faithfulness evaluates grounding in retrieved context. It does not independently prove that the source document is current, legally correct or approved. Document governance and human review remain necessary.
