# Knowledge Brain — Design

## Goal

Answer questions about the Brilliant Directories support knowledge base using retrieved evidence, cite sources, abstain when evidence is insufficient, and escalate unresolved questions to human experts.

## Architecture

```text
Support sitemap (urlset / sitemapindex)
        |
        v
Recursive sitemap fetch + URL validation
        |
        v
Manifest sync (new / changed / unchanged / removed)
        |
        v
Article downloader + HTML parser
        |                         |
        |                         +--> image URL, alt, caption, context
        v
Article records
        |
        v
Text chunking + local embeddings
        |
        +--> DocumentChunk records
        +--> ArticleImage description embeddings
        +--> ExpertKnowledge embeddings
                    |
                    v
       Hybrid semantic + keyword retrieval
                    |
                    v
       Evidence filtering and context building
                    |
                    v
             Gemini answer generation
                    |
          +---------+----------+
          |         |          |
       Cited     Abstain    Escalation
       answer                |
                             v
                    Expert-approved answer
                             |
                             +--> ExpertKnowledge index
```

## Components

- **Sitemap ingestion:** HTTPX fetches XML; parser supports `urlset` and `sitemapindex`; recursive traversal uses a visited set and a sitemap-count limit.
- **Manifest synchronization:** upserts sitemap entries, reactivates seen articles, marks absent entries/articles inactive, and deletes chunks for removed articles. Empty manifests are rejected to prevent accidental mass deactivation.
- **Article parser:** extracts title, headings, paragraphs, lists and image metadata while removing common navigation/non-content elements.
- **Chunking/indexing:** article text is split into overlapping chunks and embedded locally. Image descriptions/metadata and expert answers are embedded separately.
- **Embedding model:** `sentence-transformers/all-MiniLM-L6-v2` (384-dimensional vectors).
- **Search:** hybrid semantic and keyword retrieval across article chunks and approved expert knowledge, with image evidence supported in the current implementation.
- **Answer service:** applies evidence relevance filtering, constructs grounded context, calls Gemini and formats citations; inadequate evidence can be returned as an abstention.
- **Human feedback:** pending questions can be resolved by an expert; approved answers are embedded and become retrievable knowledge.
- **Scheduler:** APScheduler triggers daily ingestion at 2:00 AM Asia/Kolkata while the API process remains running.

## Data model

- `Article`: URL, title, text, content hash, status and extraction timestamp.
- `DocumentChunk`: article foreign key, chunk index, text and serialized embedding.
- `SitemapEntry`: URL, last-modified value, status and first/last-seen timestamps.
- `ArticleImage`: article foreign key, image URL, alt text, context, analysis/description and serialized embedding.
- `Escalation`: question, status, expert answer/name and timestamps.
- `ExpertKnowledge`: approved question/answer, expert name, embedding and active status.

SQLite is the current database. Embeddings are serialized in database text fields rather than a dedicated vector database.

## Retrieval and answer flow

1. Create a local embedding for the question.
2. Retrieve candidate article chunks, image descriptions and active expert answers.
3. Combine semantic and keyword relevance signals.
4. Filter weak evidence using the answer service threshold.
5. Build a context from the selected evidence.
6. Ask Gemini to answer from the supplied context.
7. Return answer and source metadata, or insufficient-evidence/escalation output.

Development notes recorded a 0.65 semantic / 0.35 keyword blend and a 0.58 answer relevance threshold; verify these against the final source before changing them.

## Reliability and safety

- Approved-host URL validation for sitemap/article URLs.
- Bounded retries and request timeouts for sitemap fetches.
- Empty manifests rejected; existing content is not deactivated on an empty fetch.
- Removed content is marked inactive and its article chunks are deleted.
- Metadata-derived image descriptions are distinguishable from vision-model analysis.
- Provider failures are surfaced rather than replaced with fabricated answers.
- Secrets are stored in environment variables.

## Limitations and hardening

- Scheduler and ingestion job state are process-local.
- Durable checkpoints/resume are not yet established.
- Downloader concurrency should be verified; earlier code review found a sequential loop despite a semaphore.
- Chunking is primarily character/word based; topic-aware heading boundaries need further validation.
- Most images have metadata-derived descriptions, not vision analysis.
- Gemini quota exhaustion prevented valid end-to-end answer-quality evaluation on 14 Dec 2026.
