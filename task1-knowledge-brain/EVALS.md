# Knowledge Brain — Evaluation

## Latest run

- Date: 14 Dec 2026
- Test suite: `python -m pytest -q`
- Latest reported unit test result: **18 passed**
- Answer evaluation: `python evaluate_task1.py`
- Dataset: 20 questions (15 in-domain/support, 5 out-of-domain)
- CSV: `task1_evaluation_20261214_110708.csv`

## Answer-evaluation results

| Outcome | Count |
|---|---:|
| HTTP 503 / error | 17 |
| `insufficient_evidence` | 3 |
| Successful grounded answers | 0 |
| Total cases | 20 |

Server logs identified Gemini `RESOURCE_EXHAUSTED`: the configured Gemini free-tier daily request quota was exceeded. The three abstention results were for unsupported topics. The 17 errors are provider failures; they do not establish whether retrieval was correct. This run therefore **does not demonstrate successful end-to-end answer quality**.

## Coverage of the 20 prompts

In-domain topics included payment settings/gateways, tax/VAT, subscription cancellation/management, website email, general settings, design settings, homepage content, streaming discussions, finance settings and website configuration.

Out-of-domain topics included Mars satellite communications, nuclear reactor construction, Jupiter weather, personal bank loans and spacecraft launch systems.

## Unit tests

Latest observed output:

```text
18 passed in 47.60s
```

This confirms the tests present in the suite passed at that time. It does not substitute for live answer-generation evaluation.

## Required rerun

After Gemini quota resets or another provider is configured:

1. Confirm `/health` returns HTTP 200.
2. Test a few supported questions.
3. Check that each answer is supported by retrieved text.
4. Check that citations identify the actual supporting article/image/expert answer.
5. Check that unsupported questions abstain.
6. Run the 20-case evaluation once.
7. Review the CSV and manually set `review_passed` to Yes/No.
8. Record answer quality, citation correctness, abstention correctness, latency and provider errors.

Do not report a success rate or citation-accuracy percentage until a successful run has been reviewed.

## Model comparison

A controlled model comparison has not been completed. Gemini was selected because a paid Claude API was not available in the development setup. Compare models on the same prompts and retrieved context, recording groundedness, citation correctness, abstention, latency, token usage, estimated cost and provider errors. No unmeasured comparison figures are claimed.
