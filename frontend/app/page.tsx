"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

export default function Home() {
  const router = useRouter();
  const [visible, setVisible] = useState(false);
  const [lineIndex, setLineIndex] = useState(0);

  const terminalLines = [
    "$ faultline --analyze traceback.txt",
    "> parsing traceback...",
    "> retrieving relevant chunks...",
    "> root cause identified: utils.py:45",
    "> KeyError: 'age' — column missing in DataFrame",
  ];

  useEffect(() => {
    setTimeout(() => setVisible(true), 100);
    const interval = setInterval(() => {
      setLineIndex((prev) => {
        if (prev >= terminalLines.length - 1) {
          clearInterval(interval);
          return prev;
        }
        return prev + 1;
      });
    }, 600);
    return () => clearInterval(interval);
  }, []);

  return (
    <main
      style={{
        minHeight: "100vh",
        background: "#080808",
        color: "#e8e8e8",
        fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "2rem",
        position: "relative",
        overflow: "hidden",
      }}
    >
      {/* Scanline overlay */}
      <div style={{
        position: "fixed",
        inset: 0,
        backgroundImage: "repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,0.15) 2px, rgba(0,0,0,0.15) 4px)",
        pointerEvents: "none",
        zIndex: 10,
      }} />

      {/* Red glow top left */}
      <div style={{
        position: "absolute",
        top: "-200px",
        left: "-200px",
        width: "600px",
        height: "600px",
        background: "radial-gradient(circle, rgba(220,38,38,0.08) 0%, transparent 70%)",
        pointerEvents: "none",
      }} />

      {/* Grid pattern */}
      <div style={{
        position: "absolute",
        inset: 0,
        backgroundImage: "linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px)",
        backgroundSize: "48px 48px",
        pointerEvents: "none",
      }} />

      <div style={{
        maxWidth: "720px",
        width: "100%",
        position: "relative",
        zIndex: 1,
        opacity: visible ? 1 : 0,
        transform: visible ? "translateY(0)" : "translateY(20px)",
        transition: "opacity 0.6s ease, transform 0.6s ease",
      }}>

        {/* Badge */}
        <div style={{
          display: "inline-flex",
          alignItems: "center",
          gap: "8px",
          background: "rgba(220,38,38,0.1)",
          border: "1px solid rgba(220,38,38,0.3)",
          borderRadius: "2px",
          padding: "4px 12px",
          fontSize: "11px",
          color: "#ef4444",
          letterSpacing: "0.1em",
          textTransform: "uppercase",
          marginBottom: "2rem",
        }}>
          <span style={{ width: "6px", height: "6px", borderRadius: "50%", background: "#ef4444", display: "inline-block", animation: "pulse 2s infinite" }} />
          Python Bug Localization Agent
        </div>

        {/* Headline */}
        <h1 style={{
          fontSize: "clamp(2.5rem, 6vw, 4.5rem)",
          fontWeight: "800",
          lineHeight: "1.05",
          letterSpacing: "-0.03em",
          marginBottom: "1.5rem",
          fontFamily: "'JetBrains Mono', monospace",
        }}>
          Find the fault.<br />
          <span style={{ color: "#ef4444" }}>Not the code.</span>
        </h1>

        {/* Subtitle */}
        <p style={{
          fontSize: "1rem",
          color: "#888",
          lineHeight: "1.7",
          marginBottom: "2.5rem",
          maxWidth: "480px",
          fontFamily: "system-ui, sans-serif",
          fontWeight: "400",
        }}>
          Paste a traceback. Faultline indexes your repository, retrieves relevant code, and pinpoints the root cause — not just the error.
        </p>

        {/* Terminal */}
        <div style={{
          background: "#0d0d0d",
          border: "1px solid #222",
          borderRadius: "4px",
          padding: "1.25rem 1.5rem",
          marginBottom: "2.5rem",
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: "13px",
          lineHeight: "1.8",
        }}>
          <div style={{ display: "flex", gap: "6px", marginBottom: "1rem" }}>
            <div style={{ width: "10px", height: "10px", borderRadius: "50%", background: "#ef4444" }} />
            <div style={{ width: "10px", height: "10px", borderRadius: "50%", background: "#333" }} />
            <div style={{ width: "10px", height: "10px", borderRadius: "50%", background: "#333" }} />
          </div>
          {terminalLines.slice(0, lineIndex + 1).map((line, i) => (
            <div key={i} style={{
              color: line.includes("identified") ? "#ef4444" : line.startsWith("$") ? "#e8e8e8" : line.startsWith(">") ? "#666" : "#888",
              opacity: i === lineIndex ? 1 : 0.6,
              transition: "opacity 0.3s",
            }}>
              {line}
              {i === lineIndex && lineIndex < terminalLines.length - 1 && (
                <span style={{ animation: "blink 1s infinite", marginLeft: "2px" }}>▋</span>
              )}
            </div>
          ))}
        </div>

        {/* CTA */}
        <div style={{ display: "flex", gap: "1rem", alignItems: "center" }}>
          <button
            onClick={() => router.push("/analyze")}
            style={{
              background: "#ef4444",
              color: "white",
              border: "none",
              padding: "14px 32px",
              fontSize: "14px",
              fontFamily: "'JetBrains Mono', monospace",
              fontWeight: "600",
              letterSpacing: "0.05em",
              cursor: "pointer",
              borderRadius: "2px",
              transition: "background 0.2s, transform 0.1s",
            }}
            onMouseEnter={e => (e.currentTarget.style.background = "#dc2626")}
            onMouseLeave={e => (e.currentTarget.style.background = "#ef4444")}
            onMouseDown={e => (e.currentTarget.style.transform = "scale(0.98)")}
            onMouseUp={e => (e.currentTarget.style.transform = "scale(1)")}
          >
            GET STARTED →
          </button>
          <span style={{ fontSize: "12px", color: "#444", fontFamily: "system-ui" }}>
            Public Python repos only
          </span>
        </div>
      </div>

      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;800&display=swap');
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
        @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0; } }
        * { box-sizing: border-box; margin: 0; padding: 0; }
      `}</style>
    </main>
  );
}