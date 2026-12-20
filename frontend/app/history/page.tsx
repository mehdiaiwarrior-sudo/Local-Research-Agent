"use client";

import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  listHistory,
  getHistory,
  deleteHistory,
  exportReport,
  HistoryItem,
  HistoryDetail,
} from "@/lib/api";

function formatDate(iso: string): string {
  try {
    const d = new Date(iso);
    return d.toLocaleDateString("fa-IR", {
      year: "numeric",
      month: "long",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return iso;
  }
}

function triggerDownload(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

export default function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [detail, setDetail] = useState<HistoryDetail | null>(null);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [exportingFormat, setExportingFormat] = useState<"pdf" | "docx" | null>(null);

  async function refresh() {
    setLoading(true);
    setError("");
    try {
      const data = await listHistory();
      setItems(data.researches);
    } catch (e: any) {
      setError(e.message || "خطا در دریافت تاریخچه");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  async function openDetail(id: string) {
    if (expandedId === id) {
      setExpandedId(null);
      setDetail(null);
      return;
    }
    setExpandedId(id);
    setDetail(null);
    setLoadingDetail(true);
    try {
      const d = await getHistory(id);
      setDetail(d);
    } catch {
      setError("خطا در بارگذاری جزئیات");
    } finally {
      setLoadingDetail(false);
    }
  }

  async function handleDelete(id: string) {
    if (!confirm("این تحقیق حذف شود؟ این عمل قابل بازگشت نیست.")) return;
    setDeletingId(id);
    try {
      await deleteHistory(id);
      setItems((prev) => prev.filter((i) => i.id !== id));
      if (expandedId === id) {
        setExpandedId(null);
        setDetail(null);
      }
    } catch {
      setError("حذف ناموفق بود");
    } finally {
      setDeletingId(null);
    }
  }

  async function downloadReport(format: "md" | "pdf" | "docx") {
    if (!detail) return;
    const base = `research-${detail.id.slice(0, 8)}`;

    if (format === "md") {
      const blob = new Blob([detail.report], { type: "text/markdown" });
      triggerDownload(blob, `${base}.md`);
      return;
    }

    setExportingFormat(format);
    try {
      const blob = await exportReport(detail.report, format, base);
      triggerDownload(blob, `${base}.${format}`);
    } catch (e: any) {
      setError(e.message || "Export failed");
    } finally {
      setExportingFormat(null);
    }
  }

  return (
    <main className="mx-auto max-w-5xl px-8 py-10">
      <header className="mb-8 flex items-end justify-between">
        <div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-emerald-400 to-blue-400 bg-clip-text text-transparent">
            📜 تاریخچهٔ تحقیقات
          </h1>
          <p className="mt-2 text-[var(--muted)]">
            {loading
              ? "در حال بارگذاری..."
              : items.length > 0
              ? `${items.length} تحقیق ذخیره‌شده`
              : "هنوز تحقیقی ذخیره نشده"}
          </p>
        </div>
        <button
          onClick={refresh}
          disabled={loading}
          className="glass rounded-lg px-4 py-2 text-sm text-[var(--fg-secondary)] hover:bg-[var(--glass-hover)] transition disabled:opacity-50"
        >
          {loading ? "..." : "↻ بازخوانی"}
        </button>
      </header>

      {error && (
        <div className="glass rounded-xl p-4 mb-6 text-sm text-red-600 dark:text-red-400 border border-red-500/20">
          {error}
        </div>
      )}

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="glass rounded-xl h-20 animate-shimmer" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="glass rounded-2xl p-16 text-center">
          <div className="text-5xl mb-4">📭</div>
          <h3 className="text-lg font-medium text-[var(--fg-secondary)] mb-2">
            هنوز تحقیقی انجام ندادی
          </h3>
          <p className="text-sm text-[var(--muted)]">
            از صفحهٔ «تحقیق» اولین پژوهش خودت را شروع کن
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {items.map((item, idx) => {
            const isOpen = expandedId === item.id;
            return (
              <div
                key={item.id}
                className="glass rounded-xl overflow-hidden animate-fade-in-up"
                style={{ animationDelay: `${idx * 40}ms` }}
              >
                <button
                  onClick={() => openDetail(item.id)}
                  className="w-full text-right p-5 hover:bg-[var(--glass-hover)] transition flex items-start gap-4 group"
                >
                  <div className="flex-1 min-w-0">
                    <h3 className="font-medium text-[var(--fg)] mb-1.5 line-clamp-1 group-hover:text-[var(--accent-text)] transition">
                      {item.topic}
                    </h3>
                    <div className="flex flex-wrap items-center gap-3 text-xs text-[var(--muted)]">
                      <span>📅 {formatDate(item.created_at)}</span>
                      <span>🔄 {item.iterations} دور</span>
                      <span>
                        📝 {item.report_chars.toLocaleString("fa-IR")} کاراکتر
                      </span>
                    </div>
                  </div>
                  <span
                    className={`mt-1 text-[var(--muted)] transition-transform duration-200 ${
                      isOpen ? "rotate-180" : ""
                    }`}
                  >
                    ▼
                  </span>
                </button>

                {isOpen && (
                  <div className="border-t border-[var(--glass-border)] animate-fade-in">
                    {loadingDetail ? (
                      <div className="p-6 space-y-2">
                        <div className="h-3 rounded bg-[var(--surface)] animate-shimmer" />
                        <div className="h-3 rounded bg-[var(--surface)] animate-shimmer w-5/6" />
                        <div className="h-3 rounded bg-[var(--surface)] animate-shimmer w-4/6" />
                      </div>
                    ) : detail ? (
                      <div className="p-6">
                        <div className="flex flex-wrap items-center justify-between gap-3 mb-4 pb-3 border-b border-[var(--glass-border)]">
                          <div className="text-xs text-[var(--muted)]">
                            {detail.sources.length} منبع · {detail.plan.length} زیرسؤال
                          </div>
                          <div className="flex flex-wrap items-center gap-2">
                            <button
                              onClick={() => downloadReport("md")}
                              className="rounded-lg bg-[var(--surface)] px-3 py-1.5 text-xs font-medium text-[var(--fg-secondary)] hover:bg-[var(--surface-hover)] transition border border-[var(--glass-border)]"
                            >
                              دانلود .md
                            </button>
                            <button
                              onClick={() => downloadReport("docx")}
                              disabled={exportingFormat !== null}
                              className="rounded-lg bg-blue-500/20 px-3 py-1.5 text-xs font-medium text-blue-600 dark:text-blue-300 hover:bg-blue-500/30 transition disabled:opacity-50"
                            >
                              {exportingFormat === "docx" ? "..." : "دانلود .docx"}
                            </button>
                            <button
                              onClick={() => downloadReport("pdf")}
                              disabled={exportingFormat !== null}
                              className="rounded-lg bg-[var(--accent-bg)] px-3 py-1.5 text-xs font-medium text-[var(--accent-text)] hover:bg-[var(--accent-bg-hover)] transition disabled:opacity-50"
                            >
                              {exportingFormat === "pdf" ? "..." : "دانلود .pdf"}
                            </button>
                            <button
                              onClick={() => handleDelete(item.id)}
                              disabled={deletingId === item.id}
                              className="rounded-lg bg-red-500/10 px-3 py-1.5 text-xs font-medium text-red-600 dark:text-red-400 hover:bg-red-500/20 transition disabled:opacity-50"
                            >
                              {deletingId === item.id ? "..." : "🗑 حذف"}
                            </button>
                          </div>
                        </div>
                        <div className="prose-invert max-w-none text-sm">
                          <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {detail.report}
                          </ReactMarkdown>
                        </div>
                      </div>
                    ) : null}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </main>
  );
}