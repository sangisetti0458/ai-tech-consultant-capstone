import { Email, EmailCategory } from "../types/email";

interface EmailTemplate {
  category: EmailCategory;
  subject: string;
  body: string;
}

const templates: EmailTemplate[] = [
  {
    category: "billing",
    subject: "Payment failed",
    body: "My payment was declined, but the amount was deducted. Please help."
  },
  {
    category: "technical",
    subject: "Website not loading",
    body: "My website is showing an error. Can you help me fix it?"
  },
  {
    category: "billing",
    subject: "Subscription cancellation",
    body: "I want to cancel my current subscription. Please guide me."
  },
  {
    category: "account",
    subject: "Update account details",
    body: "I need to update my account information."
  },
  {
    category: "general",
    subject: "Need assistance",
    body: "I need help understanding how to use your platform."
  },
  {
    category: "sales",
    subject: "Feature request",
    body: "Can you add an option to customize the homepage?"
  },
  {
    category: "technical",
    subject: "Website completely down",
    body: "Our business website is down. Please resolve this urgently."
  },
  {
    category: "billing",
    subject: "Request for refund",
    body: "I was charged twice for my subscription. I request a refund."
  },
  {
    category: "technical",
    subject: "Email configuration",
    body: "How can I configure my business email on Outlook?"
  },
  {
    category: "general",
    subject: "Platform information",
    body: "Could you explain the features available in your platform?"
  }
];

export function generateEmails(): Email[] {
  return Array.from({ length: 50 }, (_, index) => {
    const template = templates[index % templates.length]!;

    return {
      id: index + 1,
      sender: `customer${index + 1}@example.com`,
      subject: template.subject,
      body: template.body,
      category: template.category,
      receivedAt: new Date(
        Date.now() - index * 3600000
      ).toISOString(),
      status: "pending"
    };
  });
}