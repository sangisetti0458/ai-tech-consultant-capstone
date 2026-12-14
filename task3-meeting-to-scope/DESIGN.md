# System Design – Meeting-to-Scope AI Consultant

## 1. Introduction

This document describes the architecture and design of the Meeting-to-Scope AI Consultant.

The application processes client meeting transcripts through specialized agents to generate structured consulting deliverables.

The design separates meeting analysis, feasibility assessment, scope estimation, proposal generation, and change tracking into individual responsibilities.

## 2. Architecture Overview

```text
             Client Meeting Transcript
                       |
                       v
               Meeting Analyst
                       |
                       v
             Structured Requirements
                       |
                       v
                Feasibility Agent
                       |
                       v
               Knowledge Brain
                  (Task 1)
                       |
                       v
                Scope Estimator
                       |
                       v
                 Project Scope
                       |
                       v
              Proposal Generator
                       |
                       v
                Project Proposal


             Follow-up Transcript
                       |
                       v
                 Change Tracker
                       |
                       v
               Scope Comparison
                       |
                       v
                Change Report
                       |
                       v
                Client Approval
```

## 3. Application Components

### 3.1 Meeting Analyst

**Input:** Client meeting transcript.

**Responsibilities:**
- Analyze the discussion.
- Extract project objectives.
- Identify stakeholders.
- Extract functional and non-functional requirements.
- Identify constraints and assumptions.
- Identify risks and open questions.

**Output:** Structured meeting analysis.

### 3.2 Feasibility Agent

**Input:** Extracted project requirements.

**Responsibilities:**
- Evaluate technical feasibility.
- Identify technical dependencies.
- Highlight potential implementation challenges.
- Retrieve supporting information from Knowledge Brain.
- Identify missing technical information.

**Output:** Structured feasibility assessment.

### 3.3 Scope Estimator

**Input:** Meeting analysis and feasibility information.

**Responsibilities:**
- Organize requirements into project scope.
- Identify deliverables.
- Estimate implementation effort.
- Identify assumptions and dependencies.
- Prepare project timeline information.

**Output:** Structured project scope and estimates.

### 3.4 Proposal Generator

**Input:** Project scope and estimation information.

**Responsibilities:**
- Prepare a project proposal.
- Summarize project objectives.
- Present included deliverables.
- Include effort and timeline estimates.
- Document assumptions and risks.

**Output:** Structured project proposal.

### 3.5 Change Tracker

**Input:**
- Original approved project scope.
- Follow-up client meeting transcript.

**Responsibilities:**
- Compare the original scope with follow-up requests.
- Identify added requirements.
- Identify modified requirements.
- Identify explicitly removed requirements.
- Estimate additional effort.
- Calculate revised total hours.
- Identify additional timeline and risks.
- Require client approval.

**Output:** Scope change report.

## 4. AI Service Design

The Gemini service is responsible for communicating with the configured Google Gemini model.

The implementation uses the Google Gen AI SDK.

The `generate_json()` function:

1. Receives a prompt.
2. Sends the prompt to the configured model.
3. Requests JSON output.
4. Parses the response.
5. Handles temporary provider failures with retry attempts.
6. Raises an error if a valid response cannot be obtained.

The model name is configured using the `GEMINI_MODEL` environment variable.

## 5. Knowledge Brain Integration

Task 3 communicates with Task 1 through the Knowledge Brain service.

The integration provides relevant product and technical information for feasibility analysis.

This architecture separates knowledge retrieval from meeting analysis and allows the two applications to operate as independent services.

## 6. Data Validation

Pydantic models are used to validate structured application data.

Separate models represent meeting information, feasibility assessments, project scopes, proposals, and scope change reports.

This provides a consistent structure for processing AI-generated information.

## 7. Scope Change Calculation

The Change Tracker compares the approved scope against newly requested changes.

The revised project estimate follows:

**Revised Total Hours = Original Estimated Hours + Additional Estimated Hours**

The application recalculates the revised total rather than relying on the model-generated total.

Client approval remains mandatory for scope changes.

## 8. Error Handling

The application accounts for:

- Missing API credentials.
- Invalid or incomplete transcripts.
- Empty AI responses.
- Invalid JSON responses.
- Temporary Gemini service failures.
- Knowledge Brain integration failures.
- Invalid structured output.

The Gemini integration retries selected temporary provider errors before returning a failure.

## 9. Design Decisions

| Decision | Reason |
|---|---|
| Specialized agents | Separates consulting responsibilities |
| Gemini integration | Provides language-model-based analysis |
| JSON responses | Supports structured processing |
| Pydantic validation | Validates generated data |
| Separate Knowledge Brain service | Reuses Task 1 knowledge retrieval |
| Application-side estimate calculation | Prevents inconsistent revised totals |
| Client approval requirement | Prevents unapproved scope changes |

## 10. Human Oversight

AI-generated requirements, feasibility assessments, estimates, and proposals are recommendations.

A responsible person must review important project decisions before they become approved project commitments.

Scope changes must receive client approval before being treated as part of the approved project scope.