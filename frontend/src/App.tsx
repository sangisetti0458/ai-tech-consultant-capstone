import { useState } from "react";
import "./App.css";

const API = {
  task1: import.meta.env.VITE_TASK1_API,
  task2: import.meta.env.VITE_TASK2_API,
  task3: import.meta.env.VITE_TASK3_API,
};

type Result = unknown;

export default function App() {
  const [active, setActive] = useState("overview");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<Result>(null);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [emailId, setEmailId] = useState("1");
  const [transcript, setTranscript] = useState("");
  const [emailData, setEmailData] = useState<Result>(null);

  async function request(url: string, options: RequestInit = {}) {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          "Content-Type": "application/json",
          ...options.headers,
        },
      });

      const text = await response.text();
      let data: Result;

      try {
        data = text ? JSON.parse(text) : {};
      } catch {
        data = text;
      }

      if (!response.ok) {
        throw new Error(
          typeof data === "string" ? data : JSON.stringify(data)
        );
      }

      setResult(data);
      return data;
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
      return null;
    } finally {
      setLoading(false);
    }
  }

  const menu = [
    { id: "overview", label: "Overview", icon: "⌂" },
    { id: "knowledge", label: "Knowledge Brain", icon: "◈" },
    { id: "inbox", label: "Inbox Agent", icon: "✉" },
    { id: "meetings", label: "Meeting to Scope", icon: "▤" },
  ];

  async function loadEmails() {
    const data = await request(`${API.task2}/api/emails`);
    setEmailData(data);
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">AI</div>
          <div>
            <h2>TechConsult</h2>
            <span>AI WORKSPACE</span>
          </div>
        </div>

        <p className="nav-title">WORKSPACE</p>

        {menu.map((item) => (
          <button
            key={item.id}
            className={`nav-item ${active === item.id ? "selected" : ""}`}
            onClick={() => {
              setActive(item.id);
              setResult(null);
              setError("");
            }}
          >
            <span>{item.icon}</span>
            {item.label}
          </button>
        ))}

        <div className="sidebar-bottom">
          <div className="status-dot" />
          Three AI modules
          <span className="version">v1.0</span>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace / </span>
            <strong>{menu.find((m) => m.id === active)?.label}</strong>
          </div>
          <div className="user-badge">AI</div>
        </header>

        <section className="content">
          {active === "overview" && (
            <>
              <div className="welcome">
                <span className="eyebrow">AI TECH CONSULTANT CAPSTONE</span>
                <h1>Your AI workspace.</h1>
                <p>
                  One platform. Three intelligent agents. A unified workflow.
                </p>
              </div>

              <div className="stats">
                <div className="stat-card">
                  <span>01 / KNOWLEDGE</span>
                  <h2>Knowledge Brain</h2>
                  <p>Search documents and get evidence-based answers.</p>
                  <button onClick={() => setActive("knowledge")}>
                    Open module →
                  </button>
                </div>

                <div className="stat-card">
                  <span>02 / AUTOMATION</span>
                  <h2>Inbox Agent</h2>
                  <p>Classify emails, generate drafts and review responses.</p>
                  <button onClick={() => setActive("inbox")}>
                    Open module →
                  </button>
                </div>

                <div className="stat-card">
                  <span>03 / ANALYSIS</span>
                  <h2>Meeting to Scope</h2>
                  <p>Convert meeting discussions into project scope.</p>
                  <button onClick={() => setActive("meetings")}>
                    Open module →
                  </button>
                </div>
              </div>

              <div className="info-panel">
                <h3>Platform architecture</h3>
                <p>
                  Knowledge Brain: FastAPI · Inbox Agent: Express · Meeting
                  to Scope: FastAPI · Unified React frontend.
                </p>
              </div>
            </>
          )}

          {active === "knowledge" && (
            <Module title="Knowledge Brain" subtitle="Ask questions and retrieve answers from your knowledge base.">
              <label>Enter your question</label>
              <textarea
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Example: How do I cancel my subscription?"
              />
              <button
                className="primary"
                disabled={!query.trim() || loading}
                onClick={() =>
                  request(
                    `${API.task1}/api/v1/ask?q=${encodeURIComponent(query)}&top_k=5`
                  )
                }
              >
                {loading ? "Searching..." : "Ask Knowledge Brain →"}
              </button>
            </Module>
          )}

          {active === "inbox" && (
            <Module title="Inbox Agent" subtitle="Manage emails, classifications, drafts and approvals.">
              <div className="button-row">
                <button className="primary" onClick={loadEmails} disabled={loading}>
                  Load Emails
                </button>
                <button
                  className="secondary"
                  onClick={() =>
                    request(`${API.task2}/api/drafts/generate-all`, {
                      method: "POST",
                      body: JSON.stringify({}),
                    })
                  }
                  disabled={loading}
                >
                  Generate All Drafts
                </button>
              </div>

              <label>Email ID</label>
              <input
                value={emailId}
                onChange={(e) => setEmailId(e.target.value)}
                placeholder="Enter email ID"
              />

              <div className="button-grid">
                <button onClick={() => request(`${API.task2}/api/emails/${emailId}/draft`, { method: "POST" })}>
                  Generate Draft
                </button>
                <button onClick={() => request(`${API.task2}/api/emails/${emailId}/approve`, { method: "POST" })}>
                  Approve Draft
                </button>
                <button onClick={() => request(`${API.task2}/api/emails/${emailId}/reject`, { method: "POST" })}>
                  Reject Draft
                </button>
                <button onClick={() => request(`${API.task2}/api/feedback`)}>
                  View Feedback
                </button>
              </div>

              {emailData !== null && (
                <div className="result-box">
                  <h3>Email list</h3>
                  <pre>{JSON.stringify(emailData, null, 2)}</pre>
                </div>
              )}
            </Module>
          )}

          {active === "meetings" && (
            <Module title="Meeting to Scope" subtitle="Transform meeting transcripts into structured project requirements.">
              <label>Meeting transcript</label>
              <textarea
                className="large-textarea"
                value={transcript}
                onChange={(e) => setTranscript(e.target.value)}
                placeholder="Paste your meeting transcript here..."
              />

              <div className="button-row">
                <button
                  className="primary"
                  disabled={!transcript.trim() || loading}
                  onClick={() =>
                    request(`${API.task3}/api/meetings/analyze`, {
                      method: "POST",
                      body: JSON.stringify({ transcript }),
                    })
                  }
                >
                  Analyze Meeting →
                </button>

                <button
                  className="secondary"
                  onClick={() => request(`${API.task3}/health`)}
                >
                  Check API Health
                </button>
              </div>

              <p className="hint">
                Analysis, feasibility, scope estimation and change tracking
                are available through the Task 3 API.
              </p>
            </Module>
          )}

          {loading && <div className="loading">Processing your request...</div>}
          {error && <div className="error-box">Error: {error}</div>}

          {result !== null && (
            <div className="result-box">
              <div className="result-heading">
                <h3>API Response</h3>
                <span>SUCCESS</span>
              </div>
              <pre>{typeof result === "string" ? result : JSON.stringify(result, null, 2)}</pre>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}

function Module({
  title,
  subtitle,
  children,
}: {
  title: string;
  subtitle: string;
  children: React.ReactNode;
}) {
  return (
    <div className="module">
      <span className="eyebrow">AI MODULE</span>
      <h1>{title}</h1>
      <p className="subtitle">{subtitle}</p>
      <div className="form-card">{children}</div>
    </div>
  );
}
