import { describe, it, expect } from "vitest";
import { generateEmails } from "../src/data/emailGenerator";
import { classifyEmail } from "../src/services/classificationService";

describe("Email Generator", () => {
  it("should generate exactly 50 emails", () => {
    expect(generateEmails()).toHaveLength(50);
  });

  it("should generate unique email IDs", () => {
    const emails = generateEmails();
    const ids = emails.map(email => email.id);

    expect(new Set(ids).size).toBe(50);
  });

  it("should generate valid sender addresses", () => {
    const emails = generateEmails();

    expect(emails[0]?.sender).toBe("customer1@example.com");
  });

  it("should set all emails to pending", () => {
    const emails = generateEmails();

    expect(emails.every(email => email.status === "pending")).toBe(true);
  });
});

describe("Email Classification", () => {
  it("should classify payment issues as billing", () => {
    const result = classifyEmail({
      id: 1,
      sender: "customer@example.com",
      subject: "Payment failed",
      body: "My payment failed and money was deducted.",
      receivedAt: new Date().toISOString(),
      status: "pending"
    });

    expect(result.category).toBe("billing");
  });

  it("should detect urgent emails", () => {
    const result = classifyEmail({
      id: 2,
      sender: "customer@example.com",
      subject: "Urgent website issue",
      body: "Our website is down. Please fix immediately.",
      receivedAt: new Date().toISOString(),
      status: "pending"
    });

    expect(result.priority).toBe("high");
  });

  it("should return a valid confidence score", () => {
    const result = classifyEmail({
      id: 3,
      sender: "customer@example.com",
      subject: "General question",
      body: "I need some information.",
      receivedAt: new Date().toISOString(),
      status: "pending"
    });

    expect(result.confidence).toBeGreaterThan(0);
    expect(result.confidence).toBeLessThanOrEqual(1);
  });
});