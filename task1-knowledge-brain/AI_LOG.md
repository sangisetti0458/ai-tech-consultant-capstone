# AI Development Log — Knowledge Brain

## Tools and models

- Python 3.11, VS Code and PowerShell.
- FastAPI, SQLAlchemy, SQLite, HTTPX, BeautifulSoup and lxml.
- `sentence-transformers/all-MiniLM-L6-v2` for local embeddings.
- Google GenAI SDK / Gemini for answer generation and a small amount of image analysis.
- Pytest for automated tests.

## Model choice

Gemini was used for the generative layer because a paid Claude API was not available in the development setup. No controlled comparison was performed, so this is an availability/cost-driven implementation choice, not a claim that Gemini outperforms Claude.

## AI-assisted development

AI assistance supported architecture planning, code drafting/review, debugging, evaluation-question design and documentation across ingestion, parsing, chunking, indexing, retrieval, answer generation, escalation and tests. Code was run and checked locally using API calls and pytest. Add any additional tools, prompts or manual changes actually used if the submission requires a complete prompt transcript.

## Recorded development state

- 1,719 active articles.
- 8,547 article chunks.
- 6,716 extracted images.
- 1,768 image descriptions and embeddings.
- One active expert answer.
- Latest automated tests: 18 passed.
- API health/info/articles/escalations endpoints returned HTTP 200 during manual checks.
- The 20-case answer evaluation on 14 Dec 2026 returned 17 HTTP 503 errors due to Gemini daily free-tier quota exhaustion; three out-of-domain prompts returned `insufficient_evidence`.
- The scheduler runs in-process while the API is running.

## Image-analysis integrity

The 1,768 image descriptions are not all vision-model outputs. Earlier inspection reported 5 actual Gemini vision analyses, 1,763 metadata fallbacks and 4,948 images without descriptive metadata. Metadata fallbacks must not be described as image understanding.

## Limitations

The evaluation did not pass end-to-end. The scheduler/job state is process-local. Durable ingestion checkpoints/resume and controlled model comparison are not yet demonstrated. This log summarizes recorded decisions and should be supplemented with any additional actual prompts/tools used during development.
