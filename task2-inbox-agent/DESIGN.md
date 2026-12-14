# Inbox Agent — Design

## 1. Purpose

The Inbox Agent turns incoming support messages into categorized, prioritized, evidence-aware response drafts. It is designed as a human-in-the-loop assistant: it prepares drafts but does not send them.

## 2. High-level architecture

```text
Client / API caller
       |
       v
Express API (src/index.ts)
       |
       +--> Email generator / in-memory email collection
       |
       +--> Classification service
       |       +--> category
       |       +--> priority
       |       +--> confidence
       |
       +--> Draft service
       |       |
       |       +--> Knowledge Brain service (HTTP)
       |       |       |
       |       |       +--> Task 1 FastAPI service
       |       |               +--> retrieval
       |       |               +--> answer / insufficient evidence
       |       |               +--> source references
       |       |
       |       +--> feedback learning profile
       |       +--> safe fallback draft
       |
       +--> Approval / rejection endpoints
               |
               v
       feedbackStore.ts
               |
               v
       data/feedback.json
```

## 3. Main components

### API layer — `src/index.ts`

Provides HTTP endpoints for generating and listing sample emails, classifying messages, generating drafts, approving or rejecting drafts, and inspecting feedback. The current email collection is held in memory.

### Email types and generator

`src/types/email.ts` defines the email, category, status, and template types. `src/data/emailGenerator.ts` creates a fixed set of 50 sample emails for repeatable local testing.

### Classification service

`src/services/classificationService.ts` applies keyword-based rules to assign one of five categories and a priority. It also returns a confidence value. This is a deterministic baseline classifier rather than a trained classification model.

### Knowledge Brain integration

`src/services/knowledgeBrainService.ts` calls Task 1 using `KNOWLEDGE_BRAIN_URL` (default `http://127.0.0.1:8000`) and passes the customer question to the Knowledge Brain ask endpoint. The response includes a status, answer, sources, and optional escalation information.

### Draft service

`src/services/draftService.ts` combines the classification, Knowledge Brain result, and feedback-derived writing preferences. If evidence is available, it builds a response using the answer and source references. If evidence is insufficient or the service is unavailable, it uses a fallback response rather than inventing a definitive answer. Drafts retain the `needsHumanReview` flag.

### Feedback store

`src/services/feedbackStore.ts` persists approval and rejection records to `data/feedback.json`. Edited approvals can contribute simple preferences such as recognizable greetings/sign-offs and a concise-response preference. This is heuristic preference extraction, not model training.

## 4. Main workflow

1. Generate or retrieve the sample email set.
2. Classify an email and assign its priority.
3. Ask the Knowledge Brain for relevant evidence.
4. Generate an evidence-based draft, or a safe fallback if evidence is unavailable/insufficient.
5. Present the draft for human review.
6. The reviewer approves, edits and approves, or rejects the draft.
7. Persist the review action as feedback.
8. Use eligible edited approvals to inform later draft formatting.

## 5. Human review and safety

The system does not automatically send emails. Approval is an explicit API action, and the draft response marks human review as required. A configured consecutive-approval threshold is informational; automatic sending remains disabled.

When the Knowledge Brain cannot provide sufficient evidence, the draft should ask for follow-up or route the matter to a human rather than assert unsupported instructions.

## 6. State and persistence

- Emails: in-memory for the prototype; generating a new set replaces the active email set.
- Feedback: persisted locally in `data/feedback.json`.
- Knowledge content and retrieval state: owned by Task 1.

The JSON feedback store is not a transactional database and is not designed for multiple concurrent application instances.

## 7. Design trade-offs and limitations

- Keyword classification is simple and explainable but may misclassify ambiguous messages.
- Feedback preference extraction uses recognizable text patterns and a small history; it should be treated as a formatting hint only.
- The evaluation script checks structural and workflow properties, not the truth of the answer or relevance of every citation.
- Production use would require durable email/feedback storage, authentication and authorization, audit controls, rate limiting, observability, robust retries, and a real email-provider integration behind explicit approval.
