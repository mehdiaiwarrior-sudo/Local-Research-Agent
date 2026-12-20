"use client";

import { useState, useRef } from "react";
import { AgentTimeline, TimelineEvent } from "@/components/research/AgentTimeline";
import { ReportViewer } from "@/components/research/ReportViewer";
import { WS_URL } from "@/lib/api";

const SUGGESTIONS = [
  "retrieval augmented generation",
  "transformer attention mechanisms",
  "diffusion models for image generation",
  "reinforcement learning from human feedback",
];

export default function Home() {
  const [topic, setTopic] = useState("");
  const [maxIter, setMaxIter] = useState(2);
  const [events, setEvents] = useState<TimelineEvent[]>([]);
  const [report, setReport] = useState("");
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");
  const wsRef = useRef<WebSocket | null>(null);

  function startResearch() {
    if (!topic.trim() || running) return;
    setEvents([]);
    setReport("");
    setError("");
    setRunning(true);

    const ws = new WebSocket(`${WS_URL}/research/ws`);
    wsRef.current = ws;

    ws.onopen = () => {
      ws.send(JSON.stringify({ topic: topic.trim(), max_iterations: maxIter }));
    };

    ws.onmessage = (msg) => {
      try {
        const data = JSON.parse(msg.data);
        setEvents((prev) => [...prev, data]);
        if (data.node === "complete") {
          setReport(data.payload.report || "");
          setRunning(false);
        }
        if (data.node === "error") {
          setError(data.payload.message || "Unknown error");
          setRunning(false);
        }
      } catch (e) {
        console.error("parse error", e);
      }
    };

    ws.onerror = () => {
      setError("خطا در اتصال به سرور — مطمئن شو backend روی پورت 8000 در حال اجراست");
      setRunning(false);
    };

    ws.onclose = () => {
      setRunning(false);
    };
  }

  function stopResearch() {
    wsRef.current?.close();
    setRunning(false);
  }

  return (
    <main className="mx-auto max-w-4xl px-8 py-10">
      <header className="mb-10">
        <div className="inline-flex items-center gap-2 glass rounded-full px-3 py-1.5 text-xs text-[var(--accent-text)] mb-4">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
          100% محلی · بدون API خارجی
        </div>
        <h1 className="text-5xl font-bold tracking-tight bg-gradient-to-r from-emerald-400 via-teal-400 to-blue-400 bg-clip-text text-transparent animate-gradient-shift">
          Research Agent
        </h1>
        <p className="mt-3 text-[var(--muted)] text-lg">
          دستیار تحقیق خودمختار · جستجوی arXiv و وب · حافظهٔ محلی · گزارش کامل
        </p>
      </header>

      <div className="glass rounded-2xl p-6 shadow-xl shadow-emerald-500/5">
        <label className="block text-sm font-medium mb-2 text-[var(--fg-secondary)]">
          موضوع تحقیق
        </label>
        <textarea
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          disabled={running}
          rows={3}
          placeholder="مثلاً: retrieval augmented generation"
          className="w-full rounded-xl bg-[var(--input-bg)] border border-[var(--input-border)] px-4 py-3 text-base outline-none focus:border-emerald-500/50 focus:ring-2 focus:ring-emerald-500/20 transition disabled:opacity-50 resize-none text-[var(--fg)] placeholder:text-[var(--muted-light)]"
        />

        {!running && topic.trim() === "" && (
          <div className="mt-3 flex flex-wrap gap-2">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => setTopic(s)}
                className="rounded-full bg-[var(--surface)] hover:bg-[var(--accent-bg)] hover:text-[var(--accent-text)] border border-[var(--glass-border)] px-3 py-1 text-xs text-[var(--muted)] transition"
              >
                {s}
              </button>
            ))}
          </div>
        )}

        <div className="mt-5 flex flex-wrap items-center gap-4">
          <div className="flex items-center gap-2">
            <label className="text-sm text-[var(--muted)]">حداکثر دور:</label>
            <select
              value={maxIter}
              onChange={(e) => setMaxIter(Number(e.target.value))}
              disabled={running}
              className="rounded-lg bg-[var(--input-bg)] border border-[var(--input-border)] px-3 py-1.5 text-sm outline-none focus:border-emerald-500/50 text-[var(--fg)]"
            >
              <option value={1}>۱</option>
              <option value={2}>۲</option>
              <option value={3}>۳</option>
              <option value={4}>۴</option>
            </select>
          </div>

          <div className="flex-1" />

          {!running ? (
            <button
              onClick={startResearch}
              disabled={!topic.trim()}
              className="rounded-xl bg-gradient-to-r from-emerald-500 to-emerald-400 px-6 py-2.5 text-sm font-bold text-black hover:from-emerald-400 hover:to-emerald-300 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg shadow-emerald-500/30 hover:shadow-emerald-500/50"
            >
              🚀 شروع تحقیق
            </button>
          ) : (
            <button
              onClick={stopResearch}
              className="rounded-xl bg-red-500/20 px-6 py-2.5 text-sm font-medium text-red-500 dark:text-red-300 hover:bg-red-500/30 transition border border-red-500/30"
            >
              ⏹ توقف
            </button>
          )}
        </div>

        {running && (
          <div className="mt-5 flex items-center gap-3 text-sm text-[var(--accent-text)]">
            <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse-ring" />
            ایجنت در حال کار است... لطفاً صبر کن
          </div>
        )}

        {error && (
          <div className="mt-4 rounded-lg bg-red-500/10 border border-red-500/20 p-3 text-sm text-red-500 dark:text-red-400">
            ❌ {error}
          </div>
        )}
      </div>

      <AgentTimeline events={events} active={running} />

      <ReportViewer report={report} />
    </main>
  );
}