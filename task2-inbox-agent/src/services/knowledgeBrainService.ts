const KNOWLEDGE_BRAIN_URL =
  process.env.KNOWLEDGE_BRAIN_URL || "http://127.0.0.1:8000";

export interface KnowledgeAnswer {
  status: "answered" | "insufficient_evidence";
  question: string;
  answer: string;
  sources: Array<{
    source_id: number;
    source_type: string;
    title: string | null;
    score: number;
    url?: string | null;
    image_url?: string | null;
  }>;
  model: string;
  escalation?: {
    id: number;
    status: string;
    message: string;
  };
}

export async function askKnowledgeBrain(
  question: string
): Promise<KnowledgeAnswer> {
  const url = new URL("/api/v1/ask", KNOWLEDGE_BRAIN_URL);
  url.searchParams.set("q", question);
  url.searchParams.set("top_k", "5");

  const response = await fetch(url.toString(), {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
    signal: AbortSignal.timeout(30000),
  });

  if (!response.ok) {
    throw new Error(
      `Knowledge Brain API failed: HTTP ${response.status}`
    );
  }

  return (await response.json()) as KnowledgeAnswer;
}