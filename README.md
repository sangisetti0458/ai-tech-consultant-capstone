# AI Tech Consultant Capstone

An AI-powered platform consisting of three integrated applications designed to solve knowledge retrieval, email workflow automation, and meeting-to-project-scope generation.

## Projects

### 1. Knowledge Brain
An AI-powered knowledge assistant that ingests support articles, processes content, creates embeddings, and retrieves relevant information.

**Key features**
- Website and sitemap ingestion
- Content extraction and chunking
- Semantic and hybrid search
- AI-generated answers with source citations
- Insufficient-evidence handling
- Image and article retrieval

**Technology:** Python, FastAPI, SQLite, SQLAlchemy, Sentence Transformers, ChromaDB/embedding-based retrieval components, Google Gemini.

### 2. Inbox Agent
An AI-powered email assistant that generates contextual response drafts using email content and Knowledge Brain retrieval.

**Key features**
- Email generation and management
- AI-assisted response drafting
- Knowledge Brain integration
- Human approval and rejection workflow
- Feedback collection
- Controlled sending; automatic sending disabled

**Technology:** Node.js, TypeScript, Express.js, Zod, Vitest.

### 3. Meeting-to-Scope
An AI-powered assistant that converts meeting transcripts into structured project requirements and scope information.

**Key features**
- Meeting transcript analysis
- Requirement extraction
- Stakeholder and goal identification
- Feasibility analysis
- Scope generation and change tracking

**Technology:** Python, FastAPI, Pydantic, Google Gemini.

## Unified Frontend

A React-based frontend provides access to all three applications through a unified interface.

**Technology:** React, TypeScript, Vite.

## Repository Structure

```text
AI-TECH-CONSULTANT/
├── frontend/
├── task1-knowledge-brain/
├── task2-inbox-agent/
├── task3-meeting-to-scope/
└── README.md
```

Each task folder contains its own documentation, including README, DESIGN, EVALS, and AI_LOG files.

## Local Setup

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

### Task 1 – Knowledge Brain

```powershell
cd task1-knowledge-brain
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API documentation: http://127.0.0.1:8000/docs

### Task 2 – Inbox Agent

```powershell
cd task2-inbox-agent
npm install
npm run dev
```

API: http://localhost:3000

### Task 3 – Meeting-to-Scope

Use Python 3.11 and configure the required environment variables.

```powershell
cd task3-meeting-to-scope
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8002
```

API documentation: http://127.0.0.1:8002/docs

## Environment Variables

Create local `.env` files using the provided `.env.example` files where available.

Configure the required API keys and service URLs locally.

**Never commit `.env` files, service-account credentials, API keys, or passwords.**

## Architecture

The applications are separated into independent backend services and connected through the unified frontend.

- Knowledge Brain provides retrieval and contextual information.
- Inbox Agent uses contextual information to prepare email drafts.
- Meeting-to-Scope processes transcripts and generates structured project outputs.
- The frontend provides a common user interface.

## Documentation

Refer to each task folder for detailed architecture, evaluation results, implementation notes, and AI usage documentation.

## Deployment and Demo

Deployment URLs: Pending deployment.

Demo video: Pending recording.

## Security

All credentials must be supplied through environment variables. Human approval is required for email actions; automatic sending is disabled.

## Author

AI Tech Consultant Capstone Project