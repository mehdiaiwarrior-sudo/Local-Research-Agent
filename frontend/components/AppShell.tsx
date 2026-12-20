"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useTheme } from "next-themes";
import { useEffect, useState, ReactNode } from "react";

const NAV = [
  { href: "/", label: "تحقیق", icon: "🔬", desc: "شروع تحقیق جدید" },
  { href: "/history", label: "تاریخچه", icon: "📜", desc: "تحقیقات گذشته" },
  { href: "/library", label: "کتابخانه", icon: "📚", desc: "اسناد و جستجو" },
];

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const { resolvedTheme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => setMounted(true), []);

  return (
    <div className="flex min-h-screen">
      <aside className="fixed right-0 top-0 h-screen w-64 glass border-l border-[var(--glass-border)] flex flex-col">
        <div className="p-6 border-b border-[var(--glass-border)]">
          <Link href="/" className="flex items-center gap-3 group">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-500 to-blue-500 text-lg shadow-lg group-hover:scale-105 transition">
              ⚡
            </div>
            <div>
              <div className="text-base font-bold bg-gradient-to-r from-emerald-400 to-blue-400 bg-clip-text text-transparent">
                Research Agent
              </div>
              <div className="text-[10px] text-[var(--muted-light)] tracking-wider">
                LOCAL · AI · RESEARCH
              </div>
            </div>
          </Link>
        </div>

        <nav className="flex-1 p-4 space-y-1.5 overflow-y-auto">
          {NAV.map(({ href, label, icon, desc }) => {
            const active =
              href === "/" ? pathname === "/" : pathname.startsWith(href);
            return (
              <Link
                key={href}
                href={href}
                className={`group flex items-center gap-3 rounded-xl px-3 py-3 text-sm transition-all relative ${
                  active
                    ? "bg-[var(--accent-bg)] text-[var(--accent-text)]"
                    : "text-[var(--muted)] hover:text-[var(--fg)] hover:bg-[var(--glass-hover)]"
                }`}
              >
                {active && (
                  <span className="absolute right-0 top-1/2 -translate-y-1/2 h-8 w-1 rounded-l-full bg-[var(--accent)] shadow-lg shadow-emerald-500/50" />
                )}
                <span className="text-xl">{icon}</span>
                <div className="flex-1 min-w-0">
                  <div
                    className={`font-medium ${
                      active ? "text-[var(--accent-text)]" : ""
                    }`}
                  >
                    {label}
                  </div>
                  <div className="text-[11px] text-[var(--muted-light)] mt-0.5">
                    {desc}
                  </div>
                </div>
              </Link>
            );
          })}
        </nav>

        {/* Theme toggle */}
        <div className="px-4 pb-2">
          <button
            onClick={() => setTheme(resolvedTheme === "dark" ? "light" : "dark")}
            className="w-full flex items-center justify-between rounded-xl px-3 py-2.5 text-sm text-[var(--muted)] hover:text-[var(--fg)] hover:bg-[var(--glass-hover)] transition"
            aria-label="تغییر تم"
          >
            <span className="flex items-center gap-2">
              {mounted && resolvedTheme === "dark" ? (
                <>
                  <span className="text-base">🌙</span>
                  <span>حالت تاریک</span>
                </>
              ) : (
                <>
                  <span className="text-base">☀️</span>
                  <span>حالت روشن</span>
                </>
              )}
            </span>
            <span className="text-xs text-[var(--muted-light)]">
              {mounted ? "تغییر" : ""}
            </span>
          </button>
        </div>

        <div className="p-4 border-t border-[var(--glass-border)]">
          <div className="rounded-xl bg-gradient-to-br from-emerald-500/10 to-blue-500/10 p-3 border border-emerald-500/20">
            <div className="flex items-center gap-2 mb-1">
              <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
              <span className="text-xs font-medium text-[var(--accent-text)]">
                سیستم فعال
              </span>
            </div>
            <div className="text-[11px] text-[var(--muted-light)]">
              Ollama · Qdrant · SQLite
            </div>
          </div>
        </div>
      </aside>

      <div className="flex-1 mr-64">{children}</div>
    </div>
  );
}