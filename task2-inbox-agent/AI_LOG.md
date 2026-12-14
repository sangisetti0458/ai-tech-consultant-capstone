# AI Usage and Development Log

## AI-assisted development

AI assistance was used during implementation to help design and refine:
- The email classification and drafting workflow.
- The HTTP integration between the Inbox Agent and the Knowledge Brain.
- Safe fallback behavior for insufficient evidence and provider failures.
- Human approval, edited approval, rejection, and feedback persistence.
- A heuristic feedback preference profile.
- TypeScript evaluation tooling and project documentation.

The developer reviewed and ran the resulting code locally. The recorded local checks are documented in `EVALS.md`.

## Model and provider decision

The assignment called for Claude as the central model. During development, Gemini was used for the Knowledge Brain integration because Claude API access was not available within the project's practical constraints. This is a deviation from the requested model choice and should be disclosed during review.

The Inbox Agent itself calls the Knowledge Brain API; it does not directly call a model provider for every email. Model/provider configuration belongs to Task 1.

## Human oversight

AI-generated content is treated as a draft. The application requires human review and does not automatically send email. Review actions are persisted so edited approvals can inform limited formatting preferences in later drafts.

## Limitations

- The feedback preference mechanism is heuristic. It is not fine-tuning and does not establish that the model has learned a user's preferences reliably.
- The evaluation's 100% pass rate applies only to its defined structural checks.
- The evaluation does not establish factual correctness or citation relevance.
- Knowledge Brain availability and evidence coverage affect the generated draft path.
- Provider/model choice differs from the assignment's Claude requirement.

## Development note

Do not add secrets, API keys, private customer data, or unredacted credentials to this log or to version control. Update this file when the model/provider, prompts, major design decisions, or evaluation methodology changes.
