import fs from "node:fs";
import path from "node:path";

const BASE_URL = "http://localhost:3000";
const CASE_LIMIT = 20;

interface Email {
  id: number;
  subject?: string;
}

interface DraftResult {
  emailId: number;
  category: string;
  priority: string;
  confidence: number;
  draft: string;
  needsHumanReview: boolean;
  knowledgeStatus: string;
  sources: unknown[];
}

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, options);

  if (!response.ok) {
    throw new Error(`${response.status}: ${await response.text()}`);
  }

  return response.json() as Promise<T>;
}

async function main() {
  console.log("Starting Inbox Agent evaluation...");

  await request(`${BASE_URL}/api/emails/generate`, {
    method: "POST",
  });

  const response = await request<Email[] | { emails: Email[] }>(
    `${BASE_URL}/api/emails`
  );

  const emails = Array.isArray(response) ? response : response.emails;

  if (!emails || emails.length < CASE_LIMIT) {
    throw new Error("Could not retrieve at least 20 generated emails.");
  }

  const results: Record<string, unknown>[] = [];

  for (const email of emails.slice(0, CASE_LIMIT)) {
    console.log(`Evaluating email ${email.id}...`);

    try {
      const result = await request<DraftResult>(
        `${BASE_URL}/api/emails/${email.id}/draft`,
        { method: "POST" }
      );

      const checks = {
        validCategory: [
          "billing", "technical", "account", "sales", "general",
        ].includes(result.category),

        validPriority: ["low", "medium", "high"].includes(result.priority),

        validConfidence:
          typeof result.confidence === "number" &&
          result.confidence >= 0 &&
          result.confidence <= 1,

        nonEmptyDraft:
          typeof result.draft === "string" &&
          result.draft.trim().length > 0,

        humanReviewRequired: result.needsHumanReview === true,

        validKnowledgeStatus: [
          "answered",
          "insufficient_evidence",
          "unavailable",
          "error",
        ].includes(result.knowledgeStatus),

        sourcesReturned: Array.isArray(result.sources),
      };

      const passed = Object.values(checks).every(Boolean);

      results.push({
        emailId: email.id,
        subject: email.subject ?? "",
        category: result.category,
        priority: result.priority,
        confidence: result.confidence,
        knowledgeStatus: result.knowledgeStatus,
        sourceCount: result.sources?.length ?? 0,
        passed,
        checks: JSON.stringify(checks),
        error: "",
      });

      console.log(passed ? "PASS" : "FAIL", email.id);
    } catch (error) {
      results.push({
        emailId: email.id,
        subject: email.subject ?? "",
        passed: false,
        error: error instanceof Error ? error.message : String(error),
      });

      console.log("ERROR", email.id, error);
    }
  }

  const passed = results.filter((item) => item.passed === true).length;

  const columns = [
    "emailId",
    "subject",
    "category",
    "priority",
    "confidence",
    "knowledgeStatus",
    "sourceCount",
    "passed",
    "checks",
    "error",
  ];

  const escapeCsv = (value: unknown) =>
    `"${String(value ?? "").replace(/"/g, '""')}"`;

  const csv = [
    columns.join(","),
    ...results.map((row) =>
      columns.map((column) => escapeCsv(row[column])).join(",")
    ),
  ].join("\n");

  fs.mkdirSync("evaluation-results", { recursive: true });

  const filename = `evaluation-results/inbox-evaluation-${Date.now()}.csv`;

  fs.writeFileSync(path.resolve(filename), csv);

  console.log("\nEvaluation completed.");
  console.log(`Total cases: ${results.length}`);
  console.log(`Passed: ${passed}`);
  console.log(`Failed: ${results.length - passed}`);
  console.log(`Pass rate: ${((passed / results.length) * 100).toFixed(1)}%`);
  console.log(`CSV saved: ${filename}`);
}

main().catch((error) => {
  console.error("Evaluation failed:", error);
  process.exit(1);
});