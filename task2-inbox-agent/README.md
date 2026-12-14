# Inbox Agent

A TypeScript/Express email-support assistant that generates sample customer emails, classifies them, retrieves supporting information from the Knowledge Brain service, and prepares response drafts for human review.

## Features

- Generates 50 sample emails for local development.
- Classifies messages into `billing`, `technical`, `account`, `sales`, and `general`.
- Assigns a priority and confidence score.
- Calls the Task 1 Knowledge Brain API for supporting answers and source references.
- Generates a draft when evidence is available and a safe fallback when evidence is insufficient or the service is unavailable.
- Supports draft approval, edited approval, and rejection.
- Persists feedback records in `data/feedback.json`.
- Uses eligible edited approvals to derive simple drafting preferences.
- Requires human review. The application does not automatically send email.

## Requirements

- Node.js and npm
- Task 1 Knowledge Brain running locally for retrieval-backed drafts

## Setup

```powershell
npm install
```

Create a `.env` file if needed:

```env
KNOWLEDGE_BRAIN_URL=http://127.0.0.1:8000
```

Do not commit API keys or secrets. Keep `.env` out of version control.

## Run

Start Task 1 separately, then start the Inbox Agent:

```powershell
npm run dev
```

The Inbox Agent runs at `http://localhost:3000`.

## Main API routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/emails/generate` | Generate 50 sample emails |
| GET | `/api/emails` | List generated emails |
| POST | `/api/emails/classify` | Classify an email |
| POST | `/api/emails/:id/draft` | Generate a draft for one email |
| POST | `/api/drafts/generate-all` | Generate drafts for the email set |
| POST | `/api/emails/:id/approve` | Approve a draft, optionally with edits |
| POST | `/api/emails/:id/reject` | Reject a draft |
| GET | `/api/feedback` | Inspect persisted feedback and approval count |

Request and response shapes are defined by the implementation in `src/index.ts` and the service/type files.

## Tests and evaluation

Run the TypeScript compiler check and unit tests:

```powershell
npx tsc --noEmit
npm test
```

Run the 20-case evaluation while the Inbox Agent and Knowledge Brain are running:

```powershell
npx tsx scripts/evaluate.ts
```

The evaluation writes a timestamped CSV under `evaluation-results/`.

Recorded run: 20/20 cases passed the script's structural checks (100%). The Knowledge Brain status distribution was:
- `answered`: 12
- `insufficient_evidence`: 5
- `unavailable`: 3

This is a workflow/response-shape pass rate, not proof that every generated answer or citation is factually correct. Human review remains required.

## Project structure

```text
src/
  index.ts
  services/
    classificationService.ts
    draftService.ts
    feedbackStore.ts
    knowledgeBrainService.ts
  types/
    email.ts
scripts/
  evaluate.ts
tests/
data/
evaluation-results/
```

## Safety and limitations

- Drafts are suggestions, not sent messages.
- A human must review every draft.
- Retrieval quality depends on the Task 1 Knowledge Brain and its indexed content.
- The current feedback-learning mechanism is heuristic and based on a small set of edited approvals; it is not model fine-tuning.
- Feedback is stored locally in a JSON file. This is suitable for the prototype, not concurrent multi-instance production use.
- The evaluation checks expected output structure and safety flags. It does not independently grade semantic correctness, factual accuracy, or citation relevance.
