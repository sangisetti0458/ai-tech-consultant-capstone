# AI Development Log – Meeting-to-Scope AI Consultant

## 1. Project Objective

The objective of this project is to build an AI-powered consulting
application that converts client meeting transcripts into structured
project requirements, feasibility assessments, project scopes,
estimates, and proposals.

The application also identifies changes requested during follow-up
meetings.

## 2. AI Technologies

- Google Gemini API
- Google Gen AI SDK
- ChatGPT for development assistance

## 3. AI Agent Design

The application uses specialized agents for separate consulting tasks.

### Meeting Analyst

Uses AI to interpret meeting transcripts and extract project
information, requirements, stakeholders, assumptions, risks,
constraints, and open questions.

### Feasibility Agent

Uses AI to assess technical feasibility and incorporates relevant
information retrieved from the Task 1 Knowledge Brain service.

### Scope Estimator

Uses structured project information to prepare project scope and
effort estimates.

### Proposal Generator

Generates structured project proposals based on the extracted
requirements and project estimates.

### Change Tracker

Compares the original approved scope with follow-up meeting
discussions to identify added, modified, and explicitly removed
requirements.

## 4. Prompt Engineering

Prompts were designed to encourage structured and reliable outputs.

Important prompt instructions include:

- Return structured JSON.
- Avoid inventing client commitments.
- Distinguish confirmed requirements from discussions.
- Identify missing project information.
- Avoid duplicate scope changes.
- Keep effort estimates non-negative.
- Do not assume requirements have been removed unless explicitly stated.
- Require client approval for scope changes.

## 5. Structured Output and Validation

The Gemini service requests JSON responses.

The application parses the generated response and validates
structured data using Pydantic models.

Application logic recalculates revised project hours instead of
blindly trusting the model-generated total.

## 6. Knowledge Retrieval

Task 3 integrates with Task 1 Knowledge Brain.

The integration provides supporting technical and product
information during feasibility analysis.

This allows the application to reuse an existing knowledge
retrieval component.

## 7. Reliability Improvements

The Gemini service implements retry handling for selected temporary
provider errors.

The application also handles empty and invalid JSON responses.

Provider availability and API limits remain external dependencies.

## 8. Human Review

AI-generated project requirements, feasibility assessments,
estimates, and proposals are recommendations.

Human review is necessary before accepting important project
decisions.

Scope changes require client approval.

## 9. Testing and Evaluation

A dataset containing 20 evaluation cases was created.

Evaluation results are stored as timestamped CSV reports.

Some evaluation cases encountered Gemini HTTP 502 and 503 errors.
These provider failures were documented rather than counted as
successful AI evaluations.

## 10. Known Limitations

- Model responses may vary.
- External API availability affects execution.
- Incomplete transcripts can produce incomplete analysis.
- Estimates require human validation.
- Further testing is required for production readiness.

## 11. Future Improvements

- Improve deterministic evaluation using mocked model responses.
- Add persistent project history.
- Improve scope-change accuracy.
- Add proposal export.
- Integrate all three tasks through a unified frontend.
- Deploy the complete application.