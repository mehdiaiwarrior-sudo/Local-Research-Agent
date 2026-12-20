"use client";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import {
  uploadDocument,
  searchDocuments,
  listDocuments,
  DocumentInfo,
  SearchResult,
} from "@/lib/api";

export default function LibraryPage() {
  const [docs, setDocs] = useState<DocumentInfo[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadMsg, setUploadMsg] = useState("");

  const [query, setQuery] = useState("");
  const [searching, setSearching] = useState(false);
  const [results, setResults] = useState<SearchResult[]>([]);
  const [searchedQuery, setSearchedQuery] = useState("");

  const fileInputRef = useRef<HTMLInputElement>(null);

  async function refresh() {
    setLoading(true);
    try {
      const data = await listDocuments();
      setDocs(data.documents);
      setTotal(data.total);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setUploadMsg("");
    try {
      const res = await uploadDocument(file);
      setUploadMsg(`✅ ${res.filename} — ${res.chunks} تکه، ${res.chars} کاراکتر`);
      await refresh();
    } catch (err: any) {
      setUploadMsg(`❌ خطا: ${err.message || err}`);
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  }

  async function handleSearch() {
    if (!query.trim()) return;
    setSearching(true);
    try {
      const res = await searchDocuments(query.trim(), 6);
      setResults(res.results);
      setSearchedQuery(query.trim());
    } catch (e) {
      console.error(e);
    } finally {
      setSearching(false);
    }
  }

  return (
    <main className="mx-auto max-w-5xl px-8 py-10">
      <div className="mb-8">
        <h1 className="text-4xl font-bold tracking-tight bg-gradient-to-r from-emerald-400 to-blue-400 bg-clip-text text-transparent">
          📚 کتابخانه
        </h1>
        <p className="mt-2 text-[var(--muted)]">آپلود و جستجو در اسناد محلی</p>
      </div>

      {/* آپلود */}
      <section className="glass rounded-2xl p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4 text-[var(--fg)]">آپلود سند</h2>
        <div className="flex items-center gap-4">
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.docx,.md,.txt"
            onChange={handleFileChange}
            disabled={uploading}
            className="hidden"
          />
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="rounded-lg bg-emerald-500 px-5 py-2 text-sm font-medium text-black hover:bg-emerald-400 transition disabled:opacity-50"
          >
            {uploading ? "در حال آپلود..." : "انتخاب فایل"}
          </button>
          <span className="text-sm text-[var(--muted-light)]">
            PDF, DOCX, MD, TXT
          </span>
        </div>
        {uploadMsg && (
          <p className="mt-3 text-sm text-[var(--fg-secondary)]">{uploadMsg}</p>
        )}
      </section>

      {/* لیست اسناد */}
      <section className="glass rounded-2xl p-6 mb-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-[var(--fg)]">
            اسناد ذخیره‌شده
            <span className="ml-2 text-sm font-normal text-[var(--muted-light)]">
              ({total})
            </span>
          </h2>
          <button
            onClick={refresh}
            disabled={loading}
            className="text-sm text-[var(--muted)] hover:text-[var(--fg)] transition"
          >
            {loading ? "..." : "↻ بازخوانی"}
          </button>
        </div>

        {docs.length === 0 ? (
          <p className="text-sm text-[var(--muted)]">هنوز سندی ذخیره نشده.</p>
        ) : (
          <div className="space-y-2">
            {docs.map((d) => (
              <div
                key={d.source_id}
                className="rounded-xl border border-[var(--glass-border)] bg-[var(--surface)] p-3"
              >
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium truncate max-w-[70%] text-[var(--fg)]">
                    {d.filename || "(unnamed)"}
                  </p>
                  <span className="text-xs text-[var(--muted-light)] shrink-0">
                    {d.chunks} تکه · {d.source_type}
                  </span>
                </div>
                {d.preview && (
                  <p className="mt-1 text-xs text-[var(--muted)] line-clamp-2">
                    {d.preview}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}
      </section>

      {/* جستجو */}
      <section className="glass rounded-2xl p-6">
        <h2 className="text-lg font-semibold mb-4 text-[var(--fg)]">
          جستجوی معنایی
        </h2>
        <div className="flex gap-3">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            placeholder="مثلاً: what is RAG?"
            className="flex-1 rounded-lg bg-[var(--input-bg)] border border-[var(--input-border)] px-4 py-2.5 text-sm outline-none focus:border-emerald-500/50 text-[var(--fg)] placeholder:text-[var(--muted-light)]"
          />
          <button
            onClick={handleSearch}
            disabled={searching || !query.trim()}
            className="rounded-lg bg-emerald-500 px-5 py-2 text-sm font-medium text-black hover:bg-emerald-400 transition disabled:opacity-50"
          >
            {searching ? "..." : "جستجو"}
          </button>
        </div>

        {searchedQuery && (
          <div className="mt-5">
            <p className="text-xs text-[var(--muted-light)] mb-3">
              نتایج برای «{searchedQuery}»
            </p>
            {results.length === 0 ? (
              <p className="text-sm text-[var(--muted)]">نتیجه‌ای پیدا نشد.</p>
            ) : (
              <div className="space-y-3">
                {results.map((r, i) => (
                  <div
                    key={i}
                    className="rounded-xl border border-[var(--glass-border)] bg-[var(--surface)] p-4"
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-xs font-medium text-[var(--accent-text)]">
                        {r.filename || "(unnamed)"}
                      </span>
                      <span className="text-xs text-[var(--muted-light)]">
                        امتیاز: {r.score.toFixed(3)}
                      </span>
                    </div>
                    <p className="text-sm text-[var(--fg-secondary)] leading-relaxed">
                      {r.text}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </section>
    </main>
  );
}