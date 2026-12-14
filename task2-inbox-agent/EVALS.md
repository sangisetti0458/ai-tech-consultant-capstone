# Inbox Agent — Evaluation

## Evaluation run

- Evaluation script: `scripts/evaluate.ts`
- Run command: `npx tsx scripts/evaluate.ts`
- Cases evaluated: 20
- Passed: 20
- Failed: 0
- Script pass rate: 100%
- CSV output: `evaluation-results/inbox-evaluation-1797234180614.csv`

## Knowledge Brain result distribution

| Knowledge status | Cases |
|---|---:|
| `answered` | 12 |
| `insufficient_evidence` | 5 |
| `unavailable` | 3 |
| **Total** | **20** |

## What the evaluation checks

For each generated email, the script checks that:
- The category is one of the supported categories.
- The priority is one of `low`, `medium`, or `high`.
- Confidence is numeric and between 0 and 1.
- The generated draft is non-empty.
- Human review is required.
- The Knowledge Brain status is one of the recognized statuses.
- Sources are returned as an array.

## Interpretation

The 20/20 result means all 20 cases satisfied the evaluation script's structural checks. It does **not** mean that 100% of responses are factually correct, that all citations are relevant, or that classification is perfect. The three `unavailable` cases and five `insufficient_evidence` cases show why the fallback path is important.

The Knowledge Brain `answered` status means the service returned an answer; it is not an independent factuality score. Review answer content and source relevance before using any draft.

## Existing automated tests

The recorded Vitest run passed:
- Test files: 1 passed
- Tests: 7 passed

The recorded TypeScript check `npx tsc --noEmit` also completed without reported errors.

## Known evaluation gaps

The current 20-case script does not independently measure:
- Semantic classification accuracy against human-labelled ground truth.
- Factual correctness of generated answers.
- Citation precision or recall.
- Quality of fallback wording.
- Whether feedback learning improves reviewer acceptance.
- Approval/rejection API behavior across a comprehensive set of automated integration tests.

These should be added before production deployment. The current evaluation is a prototype workflow and output-contract check.
