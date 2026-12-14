# Evaluation Report – Meeting-to-Scope AI Consultant

## 1. Evaluation Objective

The objective of this evaluation is to assess whether the Meeting-to-Scope application can process client meeting transcripts and generate useful structured project consulting outputs.

The evaluation also checks how the application handles follow-up discussions and scope changes.

## 2. Evaluation Dataset

The evaluation dataset is stored in:

`evaluations/task3_cases.json`

The dataset contains 20 test cases, identified as TC01 through TC20.

## 3. Evaluation Execution

The evaluation runner is:

`evaluations/run_evaluation.py`

Execute it using:

```powershell
python evaluations/run_evaluation.py
```

The runner sends evaluation inputs to the meeting analysis API and records the results.

Each run generates a timestamped CSV report in the evaluations directory.

## 4. Evaluation Coverage

The test cases cover different aspects of the consulting workflow:

| Area | Evaluation objective |
|---|---|
| Transcript analysis | Extract useful information from meeting discussions |
| Requirements | Identify project requirements |
| Stakeholders | Identify relevant stakeholders |
| Constraints | Extract project limitations |
| Risks | Identify potential project risks |
| Assumptions | Identify assumptions |
| Open questions | Identify missing information |
| Feasibility | Evaluate technical feasibility |
| Scope | Organize project requirements |
| Estimation | Produce effort and timeline estimates |
| Proposals | Generate structured project proposals |
| Change tracking | Detect changes in follow-up discussions |
| Input validation | Handle insufficient or invalid input |

## 5. Observed Evaluation Results

Multiple evaluation runs were performed.

The results showed that several test cases returned successful HTTP responses and passed their individual checks.

However, some cases failed because the Gemini API returned temporary HTTP 502 or 503 errors.

These errors affected the completion of model-dependent evaluation cases.

The CSV reports preserve the outcomes of the individual runs.

## 6. Evaluation Limitations

The current evaluation has the following limitations:

1. Results depend partly on external Gemini service availability.
2. Model-generated responses can vary between executions.
3. A successful API response does not automatically guarantee factual correctness.
4. Project estimates require human validation.
5. Provider failures must be distinguished from application logic failures.

## 7. Improvements

Future evaluation improvements include:

- Add mocked AI responses for deterministic testing.
- Increase test coverage for malformed transcripts.
- Measure requirement extraction accuracy.
- Evaluate false-positive scope changes.
- Verify revised estimate calculations.
- Test Knowledge Brain failures independently.
- Measure proposal completeness.
- Repeat provider-dependent tests when Gemini is available.

## 8. Evaluation Artifacts

The generated CSV reports are stored in:

`evaluations/task3_results_*.csv`

These reports should be retained as evidence of evaluation runs.

## 9. Conclusion

The application has an implemented evaluation workflow covering 20 test cases.

Initial runs demonstrated successful processing for multiple scenarios. However, intermittent Gemini provider errors prevented all cases from completing successfully.

The evaluation should therefore be considered partially successful, not a complete pass.