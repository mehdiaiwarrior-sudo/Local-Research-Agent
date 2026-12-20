"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { exportReport } from "@/lib/api";

export function ReportViewer({ report }: { report: string }) {
  const [exporting, setExporting] = useState<"pdf" | "docx" | null>(null);
  const [error, setError] = useState("");

  if (!report) return null;

  const filename = `research-report-${Date.now()}`;

  function downloadMd() {
    const blob = new Blob([report], { type: "text/markdown" });
    triggerDownload(blob, `${filename}.md`);
  }

  async function downloadFormatted(format: "pdf" | "docx") {
    setExporting(format);
    setError("");
    try {
      const blob = await exportReport(report, format, filename);
      triggerDownload(blob, `${filename}.${format}`);
    } catch (e: any) {
      setError(e.message || "Export failed");
    } finally {
      setExporting(null);
    }
  }

  return (
    <div className="mt-10">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <h2 className="text-2xl font-bold text-[var(--fg)]">گزارش نهایی</h2>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={downloadMd}
            className="rounded-lg bg-[var(--surface)] px-3 py-1.5 text-sm font-medium text-[var(--fg-secondary)] hover:bg-[var(--surface-hover)] transition border border-[var(--glass-border)]"
          >
            دانلود .md
          </button>
          <button
            onClick={() => downloadFormatted("docx")}
            disabled={exporting !== null}
            className="rounded-lg bg-blue-500/20 px-3 py-1.5 text-sm font-medium text-blue-600 dark:text-blue-300 hover:bg-blue-500/30 transition disabled:opacity-50"
          >
            {exporting === "docx" ? "..." : "دانلود .docx"}
          </button>
          <button
            onClick={() => downloadFormatted("pdf")}
            disabled={exporting !== null}
            className="rounded-lg bg-[var(--accent-bg)] px-3 py-1.5 text-sm font-medium text-[var(--accent-text)] hover:bg-[var(--accent-bg-hover)] transition disabled:opacity-50"
          >
            {exporting === "pdf" ? "..." : "دانلود .pdf"}
          </button>
        </div>
      </div>
      {error && (
        <p className="mb-3 text-sm text-red-600 dark:text-red-400">{error}</p>
      )}
      <article className="glass rounded-2xl p-6 md:p-8 prose-invert max-w-none">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{report}</ReactMarkdown>
      </article>
    </div>
  );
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