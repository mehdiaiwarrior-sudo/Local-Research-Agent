"use client";

const LABELS: Record<string, string> = {
  start: "شروع تحقیق",
  plan: "برنامه‌ریزی",
  query: "تولید کوئری",
  search: "جستجوی منابع",
  summarize: "خلاصه‌سازی",
  reflect: "بازتاب و ارزیابی",
  write: "نگارش گزارش",
  critic: "بازبینی نهایی",
  complete: "پایان",
  error: "خطا",
};

const ICONS: Record<string, string> = {
  start: "🚀",
  plan: "🧭",
  query: "🔎",
  search: "🌐",
  summarize: "📝",
  reflect: "🤔",
  write: "✍️",
  critic: "🔍",
  complete: "✅",
  error: "❌",
};

export type TimelineEvent = {
  node: string;
  payload: any;
};

export function AgentTimeline({
  events,
  active,
}: {
  events: TimelineEvent[];
  active: boolean;
}) {
  if (events.length === 0) return null;

  return (
    <div className="mt-8">
      <h2 className="text-lg font-semibold mb-4 flex items-center gap-2 text-[var(--fg)]">
        <span>📊 مراحل ایجنت</span>
        <span className="text-xs font-normal text-[var(--muted-light)]">
          ({events.length} رویداد)
        </span>
      </h2>
      <div className="relative space-y-2">
        {events.map((e, i) => {
          const isLast = i === events.length - 1;
          const isActive = active && isLast;
          return (
            <div
              key={i}
              className={`glass flex items-start gap-3 rounded-xl p-4 transition-all animate-fade-in-up ${
                isActive ? "ring-2 ring-emerald-500/50 animate-glow" : ""
              }`}
            >
              <span
                className={`mt-0.5 flex h-8 w-8 items-center justify-center rounded-xl text-base shrink-0 ${
                  isActive
                    ? "bg-[var(--accent-bg)] ring-2 ring-emerald-500/40"
                    : "bg-[var(--surface)]"
                }`}
              >
                {ICONS[e.node] || "•"}
              </span>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-[var(--fg)]">
                  {LABELS[e.node] || e.node}
                </p>
                <EventDetails event={e} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function EventDetails({ event }: { event: TimelineEvent }) {
  const { node, payload } = event;

  if (node === "plan" && Array.isArray(payload.plan)) {
    return (
      <ul className="mt-1.5 text-xs text-[var(--muted)] space-y-1">
        {payload.plan.slice(0, 3).map((q: string, i: number) => (
          <li key={i} className="flex gap-1.5">
            <span className="text-[var(--accent)]">•</span>
            <span>{q}</span>
          </li>
        ))}
      </ul>
    );
  }

  if (node === "query" && Array.isArray(payload.queries)) {
    return (
      <p className="mt-1.5 text-xs text-[var(--muted)]">
        {payload.queries.length} کوئری: {payload.queries.slice(0, 2).join(" · ")}
      </p>
    );
  }

  if (node === "search" && Array.isArray(payload.sources)) {
    const counts: Record<string, number> = {};
    payload.sources.forEach((s: any) => {
      const t = s.source || "other";
      counts[t] = (counts[t] || 0) + 1;
    });
    return (
      <div className="mt-1.5 flex flex-wrap items-center gap-2 text-xs">
        <span className="text-[var(--muted)]">
          {payload.sources.length} منبع:
        </span>
        {counts.memory > 0 && (
          <span className="rounded-full bg-purple-500/20 text-purple-600 dark:text-purple-300 px-2 py-0.5">
            💾 {counts.memory} محلی
          </span>
        )}
        {counts.arxiv > 0 && (
          <span className="rounded-full bg-red-500/20 text-red-600 dark:text-red-300 px-2 py-0.5">
            📄 {counts.arxiv} arXiv
          </span>
        )}
        {counts.web > 0 && (
          <span className="rounded-full bg-blue-500/20 text-blue-600 dark:text-blue-300 px-2 py-0.5">
            🌐 {counts.web} وب
          </span>
        )}
      </div>
    );
  }

  if (node === "summarize" && Array.isArray(payload.summaries)) {
    return (
      <p className="mt-1.5 text-xs text-[var(--muted)]">
        {payload.summaries.length} خلاصه ساخته شد
      </p>
    );
  }

  if (node === "reflect") {
    return (
      <p className="mt-1.5 text-xs text-[var(--muted)]">
        دور {payload.iteration} ·{" "}
        {payload.done
          ? "✅ کافی"
          : `🔄 ${payload.gaps?.length || 0} شکاف باقی‌مانده`}
      </p>
    );
  }

  if (node === "complete") {
    return (
      <p className="mt-1.5 text-xs text-[var(--accent-text)]">
        گزارش{" "}
        {payload.report?.length?.toLocaleString?.("fa-IR") || 0} کاراکتر ·{" "}
        {payload.sources_count || 0} منبع
      </p>
    );
  }

  if (node === "error") {
    return (
      <p className="mt-1.5 text-xs text-red-600 dark:text-red-400">
        {payload.message}
      </p>
    );
  }

  return null;
}