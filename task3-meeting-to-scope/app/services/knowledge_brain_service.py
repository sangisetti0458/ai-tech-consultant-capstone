import os
import httpx
from dotenv import load_dotenv

load_dotenv()

KNOWLEDGE_BRAIN_URL = os.getenv(
    "KNOWLEDGE_BRAIN_URL",
    "http://127.0.0.1:8000"
)


def query_knowledge_brain(question: str) -> dict:
    try:
        response = httpx.get(
            f"{KNOWLEDGE_BRAIN_URL}/api/v1/ask",
            params={
                "q": question,
                "top_k": 5
            },
            timeout=45
        )

        response.raise_for_status()
        return response.json()

    except httpx.HTTPError as error:
        return {
            "status": "unavailable",
            "answer": "",
            "sources": [],
            "error": str(error)
        }