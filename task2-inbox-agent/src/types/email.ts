export type EmailCategory =
  | "billing"
  | "technical"
  | "account"
  | "sales"
  | "general";

export type EmailStatus =
  | "pending"
  | "classified"
  | "drafted"
  | "approved"
  | "sent";

export interface Email {
  id: number;
  sender: string;
  subject: string;
  body: string;
  receivedAt: string;
  status: EmailStatus;
  category?: EmailCategory;
  priority?: "low" | "medium" | "high";
  confidence?: number;
  draft?: string;
  reviewed?: boolean;
}

export interface EmailTemplate {
  category: EmailCategory;
  subject: string;
  body: string;
}