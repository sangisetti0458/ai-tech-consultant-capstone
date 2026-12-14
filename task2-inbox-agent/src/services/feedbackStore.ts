import fs from "node:fs";
import path from "node:path";

export interface FeedbackRecord {
  emailId: number;
  originalDraft: string;
  approvedDraft?: string;
  edited?: boolean;
  action?: "approved" | "rejected";
  timestamp: string;
}

export interface FeedbackLearningProfile {
  preferredGreeting: string;
  preferredSignoff: string;
  preferConcise: boolean;
  editedApprovalCount: number;
}

const feedbackDirectory = path.join(process.cwd(), "data");
const feedbackFile = path.join(feedbackDirectory, "feedback.json");

function ensureFile(): void {
  if (!fs.existsSync(feedbackDirectory)) {
    fs.mkdirSync(feedbackDirectory, { recursive: true });
  }

  if (!fs.existsSync(feedbackFile)) {
    fs.writeFileSync(feedbackFile, "[]", "utf-8");
  }
}

export function loadFeedback(): FeedbackRecord[] {
  ensureFile();

  try {
    const content = fs.readFileSync(feedbackFile, "utf-8");
    const records = JSON.parse(content);

    return Array.isArray(records) ? records as FeedbackRecord[] : [];
  } catch {
    return [];
  }
}

export function saveFeedback(records: FeedbackRecord[]): void {
  ensureFile();

  fs.writeFileSync(
    feedbackFile,
    JSON.stringify(records, null, 2),
    "utf-8"
  );
}

export function addFeedback(record: FeedbackRecord): FeedbackRecord[] {
  const records = loadFeedback();

  records.push(record);

  saveFeedback(records);

  return records;
}

export function getFeedbackLearningProfile(): FeedbackLearningProfile {
  const editedApprovals = loadFeedback()
    .filter(
      (record) =>
        record.action === "approved" &&
        record.edited === true &&
        Boolean(record.approvedDraft?.trim())
    )
    .slice(-10);

  const totalOriginalLength = editedApprovals.reduce(
    (sum, record) => sum + record.originalDraft.length,
    0
  );

  const totalApprovedLength = editedApprovals.reduce(
    (sum, record) => sum + (record.approvedDraft?.length ?? 0),
    0
  );

  const greetings = editedApprovals.flatMap((record) => {
    const lines = record.approvedDraft!.split(/\r?\n/).map((line) => line.trim());
    return lines.filter((line) => /^(hi|hello|dear\b.*)[,!]?$/i.test(line));
  });

  const signoffs = editedApprovals.flatMap((record) => {
    const lines = record.approvedDraft!.split(/\r?\n/).map((line) => line.trim());
    return lines.filter((line) =>
      /^(best regards|kind regards|regards|sincerely|thanks|thank you)[,!]?$/i.test(line)
    );
  });

  return {
    preferredGreeting: greetings.at(-1) ?? "Hello,",
    preferredSignoff: signoffs.at(-1)
      ? `${signoffs.at(-1)}\nSupport Team`
      : "Best regards,\nSupport Team",
    preferConcise:
      totalOriginalLength > 0 &&
      totalApprovedLength < totalOriginalLength * 0.85,
    editedApprovalCount: editedApprovals.length,
  };
}