# Meeting-to-Scope AI Consultant

## 1. Project Overview

Meeting-to-Scope is an AI-powered project consulting application that converts client meeting transcripts into structured project requirements, feasibility assessments, project scopes, effort estimates, and proposals.

It also supports follow-up meeting analysis to identify changes against an existing approved project scope.

The application uses specialized AI agents to handle different stages of the consulting workflow. It integrates with the Knowledge Brain application (Task 1) to retrieve relevant technical and product information during feasibility analysis.

## 2. Problem Statement

Client meetings frequently contain unstructured discussions, incomplete requirements, technical questions, assumptions, and changing expectations.

Manually converting these discussions into project documentation can be time-consuming and may result in missed requirements or inaccurate estimates.

This application addresses that problem by automating the initial analysis and documentation process while retaining human review for important project decisions.

## 3. Key Features

- Analyze client meeting transcripts.
- Extract functional and non-functional requirements.
- Identify stakeholders and project objectives.
- Identify assumptions, constraints, risks, and open questions.
- Assess technical feasibility using Knowledge Brain integration.
- Generate structured project scopes.
- Estimate project effort and timelines.
- Generate project proposals.
- Compare follow-up discussions against the original project scope.
- Identify added, modified, and removed requirements.
- Calculate additional effort and revised project estimates.
- Require client approval for scope changes.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| AI Model | Google Gemini |
| AI Integration | Google Gen AI SDK |
| Data Validation | Pydantic |
| HTTP Communication | HTTPX |
| Server | Uvicorn |
| Testing | Pytest |
| Configuration | Python dotenv |

## 5. Project Architecture

```text
task3-meeting-to-scope/
│
├── app/
│   ├── agents/
│   │   ├── meeting_analyst.py
│   │   ├── feasibility_agent.py
│   │   ├── scope_estimator.py
│   │   ├── proposal_generator.py
│   │   └── change_tracker.py
│   │
│   ├── models/
│   │   ├── meeting.py
│   │   ├── feasibility.py
│   │   ├── scope.py
│   │   ├── proposal.py
│   │   └── change_tracking.py
│   │
│   ├── services/
│   │   ├── gemini_service.py
│   │   └── knowledge_brain_service.py
│   │
│   ├── utils/
│   │
│   ├── main.py
│   └── __init__.py
│
├── evaluations/
│   ├── run_evaluation.py
│   ├── task3_cases.json
│   └── task3_results_*.csv
│
├── tests/
│   └── test_app.py
│
├── .env
├── .gitignore
└── requirements.txt
```

## 6. Agent Responsibilities

### Meeting Analyst

Analyzes the meeting transcript and extracts structured information, including project objectives, requirements, stakeholders, constraints, assumptions, risks, and open questions.

### Feasibility Agent

Evaluates the technical feasibility of the proposed solution. It uses the Knowledge Brain service to obtain supporting technical and product information.

### Scope Estimator

Organizes extracted requirements into a project scope and produces estimated effort and timeline information.

### Proposal Generator

Converts the structured project information into a project proposal containing the relevant scope, estimates, assumptions, and risks.

### Change Tracker

Compares the original approved project scope with a follow-up client transcript.

It identifies:
- Added requirements.
- Modified requirements.
- Explicitly removed requirements.
- Additional estimated effort.
- Revised project hours.
- Additional timeline.
- Risks and recommendations.

Scope changes require client approval.

## 7. Setup Instructions

### Prerequisites

- Python 3.11 or compatible Python version.
- Gemini API key.
- Task 1 Knowledge Brain service for feasibility integration.

### Step 1: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 2: Activate the environment

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=your_supported_gemini_model
```

Keep API credentials private and never commit `.env` to Git.

### Step 5: Start the application

```powershell
uvicorn app.main:app --reload --port 8002
```

### Step 6: Access API documentation

```text
http://127.0.0.1:8002/docs
```

## 8. Knowledge Brain Integration

Task 3 integrates with Task 1 through its Knowledge Brain service.

This integration allows the feasibility component to retrieve relevant information from the knowledge base when evaluating project requirements.

The integration helps ground feasibility assessments in available product and technical documentation.

## 9. Evaluation

The project includes 20 evaluation cases stored in:

`evaluations/task3_cases.json`

Run the evaluation using:

```powershell
python evaluations/run_evaluation.py
```

The evaluation runner generates timestamped CSV reports in the evaluations directory.

See `EVALS.md` for evaluation coverage, observed results, and limitations.

## 10. Security and Reliability

- API keys are configured through environment variables.
- Structured AI responses are parsed as JSON.
- Pydantic models validate application outputs.
- Temporary Gemini provider errors are handled through retry logic.
- Important project and scope decisions require human review.

## 11. Current Limitations

- Gemini provider availability and rate limits can interrupt AI operations.
- AI-generated estimates require business and technical validation.
- Incomplete meeting transcripts may result in unanswered questions.
- Evaluation results can vary depending on model availability and output.
- Production deployment, persistent project storage, and authentication require further implementation.

## 12. Future Improvements

- Unified frontend for Tasks 1, 2, and 3.
- Persistent project and meeting history.
- User authentication and role-based access.
- PDF proposal export.
- Improved evaluation coverage.
- Production deployment and monitoring.