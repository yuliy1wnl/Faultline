"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

export default function Analyze() {
  const router = useRouter();
  const [githubUrl, setGithubUrl] = useState("");
  const [traceback, setTraceback] = useState("");
  const [analysis, setAnalysis] = useState("");
  const [iterations, setIterations] = useState(0);
  const [loading, setLoading] = useState(false);
  const [indexing, setIndexing] = useState(false);
  const [indexed, setIndexed] = useState(false);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");

  const API = "https://faultline-backend.onrender.com";

  async function handleIndex() {
    if (!githubUrl) return;
    setIndexing(true);
    setError("");
    setStatus("Cloning and indexing repository...");
    try {
      const res = await fetch(`${API}/index`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ github_url: githubUrl }),
      });
      const data = await res.json();
      if (data.status === "already_indexed") {
        setStatus("Repository already indexed.");
      } else {
        setStatus(`Indexed ${data.chunks} chunks successfully.`);
      }
      setIndexed(true);
    } catch {
      setError("Failed to index repository.");
      setStatus("");
    } finally {
      setIndexing(false);
    }
  }

  async function handleReindex() {
    if (!githubUrl) return;
    setIndexed(false);
    setIndexing(true);
    setError("");
    setStatus("Re-indexing repository...");
    try {
      const res = await fetch(`${API}/reindex`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ github_url: githubUrl }),
      });
      const data = await res.json();
      setStatus(`Re-indexed ${data.chunks} chunks successfully.`);
      setIndexed(true);
    } catch {
      setError("Failed to re-index repository.");
      setStatus("");
    } finally {
      setIndexing(false);
    }
  }

  async function handleAnalyze() {
    if (!traceback) return;
    setLoading(true);
    setError("");
    setAnalysis("");
    setStatus("Analyzing traceback...");
    try {
      const res = await fetch(`${API}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ traceback, github_url: githubUrl }),
      });
      const data = await res.json();
      setAnalysis(data.analysis);
      setIterations(data.iterations);
      setStatus("");
    } catch {
      setError("Failed to analyze traceback.");
      setStatus("");
    } finally {
      setLoading(false);
    }
  }

  const inputStyle = {
    width: "100%",
    background: "#0d0d0d",
    border: "1px solid #222",
    color: "#e8e8e8",
    padding: "12px 16px",
    fontSize: "13px",
    fontFamily: "'JetBrains Mono', monospace",
    borderRadius: "2px",
    outline: "none",
  };

  const labelStyle = {
    fontSize: "11px",
    color: "#555",
    letterSpacing: "0.1em",
    textTransform: "uppercase" as const,
    marginBottom: "8px",
    display: "block",
    fontFamily: "'JetBrains Mono', monospace",
  };

  return (
    <main style={{
      minHeight: "100vh",
      background: "#080808",
      color: "#e8e8e8",
      fontFamily: "system-ui, sans-serif",
      padding: "2rem",
      position: "relative",
    }}>
      <div style={{
        position: "fixed",
        inset: 0,
        backgroundImage: "repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,0.15) 2px, rgba(0,0,0,0.15) 4px)",
        pointerEvents: "none",
        zIndex: 10,
      }} />

      <div style={{ maxWidth: "760px", margin: "0 auto", position: "relative", zIndex: 1 }}>

        {/* Nav */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: "3rem" }}>
          <button onClick={() => router.push("/")} style={{
            background: "none", border: "none", color: "#ef4444",
            fontFamily: "'JetBrains Mono', monospace", fontSize: "16px",
            fontWeight: "800", cursor: "pointer", letterSpacing: "-0.02em"
          }}>
            FAULTLINE
          </button>
          <span style={{ fontSize: "11px", color: "#333", fontFamily: "'JetBrains Mono', monospace" }}>
            PUBLIC PYTHON REPOS ONLY
          </span>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>

          {/* Step 1 */}
          <div style={{ border: "1px solid #1a1a1a", borderRadius: "4px", padding: "1.5rem" }}>
            <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "1.25rem" }}>
              <span style={{
                width: "24px", height: "24px", borderRadius: "2px",
                background: indexed ? "#ef4444" : "#1a1a1a",
                border: "1px solid #333", display: "flex", alignItems: "center",
                justifyContent: "center", fontSize: "11px", fontFamily: "'JetBrains Mono', monospace",
                color: indexed ? "white" : "#555", flexShrink: 0,
                transition: "background 0.3s"
              }}>
                {indexed ? "✓" : "1"}
              </span>
              <span style={{ fontSize: "13px", fontWeight: "600", letterSpacing: "0.02em" }}>
                Index Repository
              </span>
            </div>
            <label style={labelStyle}>GitHub URL</label>
            <div style={{ display: "flex", gap: "8px" }}>
              <input
                type="text"
                placeholder="https://github.com/username/repo"
                value={githubUrl}
                onChange={(e) => setGithubUrl(e.target.value)}
                style={{ ...inputStyle, flex: 1 }}
              />
              <button
                onClick={handleIndex}
                disabled={indexing || !githubUrl}
                style={{
                  background: indexed ? "#1a1a1a" : "#ef4444",
                  color: indexed ? "#555" : "white",
                  border: "1px solid " + (indexed ? "#333" : "#ef4444"),
                  padding: "12px 20px",
                  fontSize: "12px",
                  fontFamily: "'JetBrains Mono', monospace",
                  fontWeight: "600",
                  cursor: indexing || !githubUrl ? "not-allowed" : "pointer",
                  borderRadius: "2px",
                  whiteSpace: "nowrap",
                  opacity: !githubUrl ? 0.4 : 1,
                  transition: "all 0.2s",
                }}
              >
                {indexing ? "INDEXING..." : indexed ? "INDEXED ✓" : "INDEX →"}
              </button>
              {indexed && (
                <button
                  onClick={handleReindex}
                  disabled={indexing}
                  style={{
                    background: "none",
                    border: "1px solid #333",
                    color: "#555",
                    padding: "12px 16px",
                    fontSize: "12px",
                    fontFamily: "'JetBrains Mono', monospace",
                    cursor: indexing ? "not-allowed" : "pointer",
                    borderRadius: "2px",
                    whiteSpace: "nowrap",
                    transition: "all 0.2s",
                  }}
                  onMouseEnter={e => (e.currentTarget.style.color = "#e8e8e8")}
                  onMouseLeave={e => (e.currentTarget.style.color = "#555")}
                >
                  RE-INDEX
                </button>
              )}
            </div>
          </div>

          {/* Step 2 */}
          <div style={{ border: "1px solid #1a1a1a", borderRadius: "4px", padding: "1.5rem" }}>
            <div style={{ display: "flex", alignItems: "center", gap: "12px", marginBottom: "1.25rem" }}>
              <span style={{
                width: "24px", height: "24px", borderRadius: "2px",
                background: analysis ? "#ef4444" : "#1a1a1a",
                border: "1px solid #333", display: "flex", alignItems: "center",
                justifyContent: "center", fontSize: "11px", fontFamily: "'JetBrains Mono', monospace",
                color: analysis ? "white" : "#555", flexShrink: 0,
                transition: "background 0.3s"
              }}>
                {analysis ? "✓" : "2"}
              </span>
              <span style={{ fontSize: "13px", fontWeight: "600", letterSpacing: "0.02em" }}>
                Paste Traceback
              </span>
            </div>
            <label style={labelStyle}>Python Traceback</label>
            <textarea
              placeholder={"Traceback (most recent call last):\n  File \"app.py\", line 42, in process\n    ...\nKeyError: 'user_id'"}
              value={traceback}
              onChange={(e) => setTraceback(e.target.value)}
              rows={8}
              style={{ ...inputStyle, resize: "vertical" as const }}
            />
            <button
              onClick={handleAnalyze}
              disabled={loading || !traceback}
              style={{
                marginTop: "12px",
                background: loading ? "#1a1a1a" : "#ef4444",
                color: loading ? "#555" : "white",
                border: "1px solid " + (loading ? "#333" : "#ef4444"),
                padding: "12px 24px",
                fontSize: "12px",
                fontFamily: "'JetBrains Mono', monospace",
                fontWeight: "600",
                cursor: loading || !traceback ? "not-allowed" : "pointer",
                borderRadius: "2px",
                opacity: !traceback ? 0.4 : 1,
                transition: "all 0.2s",
              }}
            >
              {loading ? "ANALYZING..." : "LOCALIZE BUG →"}
            </button>
          </div>

          {/* Status */}
          {status && !error && (
            <div style={{
              border: "1px solid #1a1a1a",
              borderLeft: "3px solid #ef4444",
              padding: "12px 16px",
              fontSize: "12px",
              color: "#666",
              fontFamily: "'JetBrains Mono', monospace",
              borderRadius: "2px",
            }}>
              {status}
            </div>
          )}

          {/* Error */}
          {error && (
            <div style={{
              border: "1px solid rgba(220,38,38,0.3)",
              background: "rgba(220,38,38,0.05)",
              padding: "12px 16px",
              fontSize: "12px",
              color: "#ef4444",
              fontFamily: "'JetBrains Mono', monospace",
              borderRadius: "2px",
            }}>
              {error}
            </div>
          )}

          {/* Result */}
          {analysis && (
            <div style={{ border: "1px solid #1a1a1a", borderRadius: "4px", padding: "1.5rem" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
                <span style={{ fontSize: "11px", color: "#ef4444", fontFamily: "'JetBrains Mono', monospace", letterSpacing: "0.1em" }}>
                  ANALYSIS COMPLETE
                </span>
                <span style={{ fontSize: "11px", color: "#333", fontFamily: "'JetBrains Mono', monospace" }}>
                  {iterations} ITERATION{iterations !== 1 ? "S" : ""}
                </span>
              </div>
              <pre style={{
                fontSize: "13px",
                color: "#ccc",
                fontFamily: "'JetBrains Mono', monospace",
                whiteSpace: "pre-wrap",
                lineHeight: "1.8",
                background: "#0d0d0d",
                border: "1px solid #1a1a1a",
                padding: "1.25rem",
                borderRadius: "2px",
              }}>
                {analysis}
              </pre>
            </div>
          )}

        </div>
      </div>

      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;800&display=swap');
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        textarea::placeholder, input::placeholder { color: #333; }
      `}</style>
    </main>
  );
}