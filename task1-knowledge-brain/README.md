# Knowledge Brain — Task 1

A FastAPI-based knowledge service for the AI Tech Consultant capstone. It ingests the Brilliant Directories support knowledge base, extracts article text and image metadata, indexes content with local sentence embeddings, retrieves relevant evidence, and generates grounded answers with citations through Gemini. It also supports human escalation and approved expert answers.

> **Status (14 Dec 2026):** API health/info/articles/escalations returned HTTP 200. Latest automated tests: **18 passed**. The 20-case answer evaluation did **not** pass: 17 supported-question requests returned HTTP 503 because the configured Gemini free-tier daily request quota was exhausted; three unsupported questions returned `insufficient_evidence`.

## Implemented capabilities

- Recursive sitemap-index discovery with approved-host URL validation.
- Article downloading and parsing (title, headings, paragraphs, lists and image metadata).
- Incremental sitemap synchronization and deactivation of removed articles.
- Local embeddings using `sentence-transformers/all-MiniLM-L6-v2`.
- Article chunk indexing and hybrid semantic/keyword retrieval.
- Image description/metadata embeddings and image-aware retrieval.
- Gemini answer generation with source citations and insufficient-evidence handling.
- Human escalation and approved expert-answer indexing.
- Daily in-process ingestion scheduler (2:00 AM Asia/Kolkata).
- FastAPI endpoints and automated tests.

## Technology

Python 3.11, FastAPI, Uvicorn, SQLAlchemy, SQLite, HTTPX, BeautifulSoup, lxml, Sentence Transformers and Google GenAI SDK (Gemini).

## Setup

Run from this directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `.env` from `.env.example` and set your Gemini credentials. Never commit `.env`.

```env
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=your_configured_model
```

Start the API:

```powershell
uvicorn app.main:app --reload
```

Swagger UI: `http://127.0.0.1:8000/docs`

## Useful commands

```powershell
python -m pytest -q
python -m py_compile app/ingestion/sitemap.py app/services/sitemap_service.py
python evaluate_task1.py
```

The evaluation makes live generation requests and consumes provider quota. Do not repeatedly run it while the provider returns quota errors.

## Observed local database state

| Item | Count |
|---|---:|
| Active articles | 1,719 |
| Article chunks | 8,547 |
| Extracted images | 6,716 |
| Images with descriptions | 1,768 |
| Images with embeddings | 1,768 |
| Active expert answers | 1 |

Image descriptions are not all vision analyses. Earlier inspection found only 5 actual Gemini vision analyses, 1,763 metadata fallbacks, and 4,948 images without descriptive metadata. Metadata fallbacks must not be represented as vision understanding.

## API

Confirmed working endpoints included `GET /health`, `GET /api/v1/info`, `GET /api/v1/articles` and `GET /api/v1/escalations`. Use `/docs` for the exact current route list and request schemas. Answer generation requires an available Gemini quota.

## Known limitations

- The latest 20-case evaluation had 17 HTTP 503 errors due to Gemini `RESOURCE_EXHAUSTED`; it does not validate answer quality.
- The scheduler runs only while the FastAPI process is alive; it is not a durable external scheduler.
- Background ingestion job state is process-local and may be lost on restart.
- Only a small subset of images received actual vision-model analysis.
- Durable crawl checkpoints/resume and a successful end-to-end model evaluation remain to be completed.
