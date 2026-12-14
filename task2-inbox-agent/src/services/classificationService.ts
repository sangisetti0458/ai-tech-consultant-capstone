import { Email, EmailCategory } from "../types/email";

interface ClassificationResult {
  category: EmailCategory;
  priority: "low" | "medium" | "high";
  confidence: number;
}

const rules: Record<EmailCategory, string[]> = {
  billing: [
    "payment", "invoice", "refund", "charge", "billing",
    "transaction", "subscription", "money"
  ],
  technical: [
    "error", "bug", "not working", "issue", "crash",
    "technical", "login problem", "failed"
  ],
  account: [
    "password", "account", "profile", "locked",
    "verification", "reset", "access"
  ],
  sales: [
    "pricing", "purchase", "demo", "plan",
    "upgrade", "sales", "discount"
  ],
  general: []
};

export function classifyEmail(email: Email): ClassificationResult {
  const content = `${email.subject} ${email.body}`.toLowerCase();

  let bestCategory: EmailCategory = "general";
  let highestScore = 0;

  for (const [category, keywords] of Object.entries(rules)) {
    const score = keywords.filter(keyword =>
      content.includes(keyword)
    ).length;

    if (score > highestScore) {
      highestScore = score;
      bestCategory = category as EmailCategory;
    }
  }

  const urgentWords = [
    "urgent",
    "immediately",
    "critical",
    "asap",
    "account blocked",
    "payment failed"
  ];

  const isUrgent = urgentWords.some(word =>
    content.includes(word)
  );

  const priority =
    isUrgent ? "high" :
    highestScore >= 2 ? "medium" : "low";

  const confidence =
    highestScore === 0 ? 0.4 :
    Math.min(0.65 + highestScore * 0.1, 0.95);

  return {
    category: bestCategory,
    priority,
    confidence
  };
}