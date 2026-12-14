import express from "express";
import cors from "cors";

import { generateEmails } from "./data/emailGenerator";
import { classifyEmail } from "./services/classificationService";
import { generateDraft } from "./services/draftService";
import type { Email } from "./types/email";

import {
  loadFeedback,
  addFeedback,
  type FeedbackRecord
} from "./services/feedbackStore.js";

const app = express();

app.use(cors());
app.use(express.json());

let emails: Email[] = [];

// Calculate consecutive unedited approvals from persistent feedback.
function getConsecutiveUneditedApprovals(): number {
  const records = loadFeedback();
  let count = 0;

  for (let i = records.length - 1; i >= 0; i--) {
    const record = records[i];

    if (
      record?.action === "approved" &&
      record.edited === false
    ) {
      count++;
    } else {
      break;
    }
  }

  return count;
}

// Health check
app.get("/health", (_req, res) => {
  res.json({
    status: "healthy",
    service: "Inbox Agent"
  });
});

// Generate 50 sample emails
app.post("/api/emails/generate", (_req, res) => {
  emails = generateEmails();

  res.json({
    message: "50 emails generated successfully",
    count: emails.length,
    emails
  });
});

// Get all emails
app.get("/api/emails", (_req, res) => {
  res.json({
    count: emails.length,
    emails
  });
});

// Classify all emails
app.post("/api/emails/classify", (_req, res) => {
  emails = emails.map((email) => {
    const result = classifyEmail(email);

    return {
      ...email,
      category: result.category,
      priority: result.priority,
      confidence: result.confidence,
      status: "classified" as const
    };
  });

  res.json({
    message: "Emails classified successfully",
    count: emails.length,
    emails
  });
});

// Generate draft for one email
app.post("/api/emails/:id/draft", async (req, res) => {
  const id = Number(req.params.id);
  const email = emails.find((item) => item.id === id);

  if (!email) {
    return res.status(404).json({
      error: "Email not found"
    });
  }

  try {
    const result = await generateDraft(email);

    email.category = result.category as NonNullable<Email["category"]>;
    email.priority = result.priority as NonNullable<Email["priority"]>;
    email.confidence = result.confidence;
    email.draft = result.draft;
    email.status = "drafted";
    email.reviewed = false;

    return res.json({
      message: "Draft generated successfully",
      ...result
    });
  } catch (error) {
    console.error("Draft generation error:", error);

    return res.status(500).json({
      error: "Draft generation failed"
    });
  }
});

// Generate drafts for all emails
app.post("/api/drafts/generate-all", async (_req, res) => {
  const results = [];

  for (const email of emails) {
    try {
      const result = await generateDraft(email);

      email.category = result.category as NonNullable<Email["category"]>;
      email.priority = result.priority as NonNullable<Email["priority"]>;
      email.confidence = result.confidence;
      email.draft = result.draft;
      email.status = "drafted";
      email.reviewed = false;

      results.push(result);
    } catch (error) {
      console.error(`Draft failed for email ${email.id}:`, error);

      results.push({
        emailId: email.id,
        error: "Draft generation failed"
      });
    }
  }

  return res.json({
    count: results.length,
    results
  });
});

// Approve a draft
app.post("/api/emails/:id/approve", (req, res) => {
  const id = Number(req.params.id);
  const email = emails.find((item) => item.id === id);

  if (!email) {
    return res.status(404).json({
      error: "Email not found"
    });
  }

  if (email.status !== "drafted" || !email.draft) {
    return res.status(409).json({
      error: "Generate a draft before approving"
    });
  }

  const originalDraft = email.draft;

  const approvedDraft =
    typeof req.body?.editedDraft === "string"
      ? req.body.editedDraft.trim()
      : originalDraft;

  if (!approvedDraft) {
    return res.status(400).json({
      error: "Approved draft cannot be empty"
    });
  }

  const edited = approvedDraft !== originalDraft;

  email.draft = approvedDraft;
  email.status = "approved";
  email.reviewed = true;

  // Save feedback permanently
  const feedback: FeedbackRecord = {
    emailId: id,
    originalDraft,
    approvedDraft,
    edited,
    action: "approved",
    timestamp: new Date().toISOString()
  };

  addFeedback(feedback);

  const consecutiveApprovals = getConsecutiveUneditedApprovals();

  return res.json({
    message: "Draft approved successfully",
    email,
    edited,
    consecutiveUneditedApprovals: consecutiveApprovals,
    automationThresholdReached: consecutiveApprovals >= 20,
    automaticSendingEnabled: false
  });
});

// Reject a draft
app.post("/api/emails/:id/reject", (req, res) => {
  const id = Number(req.params.id);
  const email = emails.find((item) => item.id === id);

  if (!email) {
    return res.status(404).json({
      error: "Email not found"
    });
  }

  if (email.status !== "drafted" || !email.draft) {
    return res.status(409).json({
      error: "No pending draft to reject"
    });
  }

  // Save rejection permanently
  const feedback: FeedbackRecord = {
    emailId: id,
    originalDraft: email.draft,
    approvedDraft: "",
    edited: true,
    action: "rejected",
    timestamp: new Date().toISOString()
  };

  addFeedback(feedback);

  delete email.draft;

  email.status = "pending";
  email.reviewed = true;

  return res.json({
    message: "Draft rejected successfully",
    email,
    consecutiveUneditedApprovals: 0
  });
});

// Get persistent feedback history
app.get("/api/feedback", (_req, res) => {
  const feedback = loadFeedback();

  res.json({
    count: feedback.length,
    consecutiveUneditedApprovals: getConsecutiveUneditedApprovals(),
    feedback
  });
});

// Start server
const PORT = Number(process.env.PORT) || 3000;

app.listen(PORT, () => {
  console.log(`Inbox Agent API running at http://localhost:${PORT}`);
});

export default app;