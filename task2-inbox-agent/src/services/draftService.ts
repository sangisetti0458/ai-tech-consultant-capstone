import type { Email } from "../types/email";
import { classifyEmail } from "./classificationService";
import { askKnowledgeBrain } from "./knowledgeBrainService";
import { getFeedbackLearningProfile } from "./feedbackStore";

export interface DraftResult {
  emailId: number;
  category: string;
  priority: string;
  confidence: number;
  draft: string;
  needsHumanReview: boolean;
  knowledgeStatus: string;
  sources: Array<{
    source_id: number;
    source_type: string;
    title: string | null;
    score: number;
    url?: string | null;
  }>;
}

export async function generateDraft(
  email: Email
): Promise<DraftResult> {
  const classification = classifyEmail(email);
  const profile = getFeedbackLearningProfile();

  let draft: string;
  let knowledgeStatus = "unavailable";

  let sources: DraftResult["sources"] = [];

  try {
    const knowledge = await askKnowledgeBrain(
      `${email.subject}\n${email.body}`
    );

    knowledgeStatus = knowledge.status;
    sources = knowledge.sources;

    if (knowledge.status === "answered") {
      draft =
        `${profile.preferredGreeting}\n\n` +
        `Thank you for contacting us.\n\n` +
        `${knowledge.answer}\n\n` +
        `Please let us know if you need any further assistance.\n\n` +
        `${profile.preferredSignoff}`;
    } else {
      draft =
        `${profile.preferredGreeting}\n\n` +
        `Thank you for contacting us.\n\n` +
        `We have received your request and forwarded it to our support team for further review. Our team will verify the details and get back to you.\n\n` +
        `Thank you for your patience.\n\n` +
        `${profile.preferredSignoff}`;
    }
  } catch (error) {
    console.error("Knowledge Brain integration error:", error);

    knowledgeStatus = "unavailable";

    draft =
      `${profile.preferredGreeting}\n\n` +
      `Thank you for contacting us.\n\n` +
      `We have received your request. Our support team will review it and get back to you shortly.\n\n` +
      `${profile.preferredSignoff}`;
  }

  // Apply the learned preference for concise responses.
  if (profile.preferConcise) {
    draft = draft.replace(
      "\n\nThank you for your patience.",
      ""
    );
  }

  return {
    emailId: email.id,
    category: classification.category,
    priority: classification.priority,
    confidence: classification.confidence,
    draft,
    needsHumanReview: true,
    knowledgeStatus,
    sources
  };
}