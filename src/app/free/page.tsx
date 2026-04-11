"use client";

import { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import Script from "next/script";

const SITE_KEY = process.env.NEXT_PUBLIC_RECAPTCHA_SITE_KEY || "";

export default function FreePlannerPage() {
  const [email, setEmail] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [sending, setSending] = useState(false);
  const [marketing, setMarketing] = useState(true);
  const [error, setError] = useState("");

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSending(true);
    setError("");

    try {
      // Get reCAPTCHA token
      const token = await new Promise<string>((resolve, reject) => {
        if (!(window as any).grecaptcha) {
          resolve(""); // Skip if not loaded
          return;
        }
        (window as any).grecaptcha.ready(() => {
          (window as any).grecaptcha.execute(SITE_KEY, { action: "free_planner" }).then(resolve).catch(reject);
        });
      });

      const resp = await fetch("/api/free-planner", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, marketing, recaptchaToken: token }),
      });

      const data = await resp.json();
      if (!resp.ok) {
        setError(data.error || "Something went wrong. Try again.");
        setSending(false);
        return;
      }
    } catch {
      setError("Something went wrong. Try again.");
      setSending(false);
      return;
    }

    setSending(false);
    setSubmitted(true);
  }

  if (submitted) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6 sm:py-24 text-center">
        <div className="rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-10 shadow-sm">
          <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-[var(--success)]/10 text-3xl">
            &#10003;
          </div>
          <h1 className="mt-6 text-2xl font-bold text-[var(--primary)]">Check your inbox!</h1>
          <p className="mt-4 text-[var(--text-light)]">
            We&apos;ve sent your free budget planner to <strong>{email}</strong>. If you don&apos;t see it, check your spam folder.
          </p>
          <Link
            href="/products"
            className="mt-8 inline-block rounded-lg bg-[var(--accent)] px-6 py-3 font-semibold text-white hover:opacity-90 transition-opacity"
          >
            Browse Full Planners
          </Link>
        </div>
      </div>
    );
  }

  return (
    <>
      <Script src={`https://www.google.com/recaptcha/api.js?render=${SITE_KEY}`} strategy="lazyOnload" />
      <div className="mx-auto max-w-4xl px-4 py-16 sm:px-6 sm:py-24">
        <div className="grid gap-12 md:grid-cols-2 md:items-center">
          {/* Left — Info */}
          <div>
            <span className="rounded-full bg-[var(--success)]/10 px-3 py-1 text-sm font-semibold text-[var(--success)]">
              100% Free
            </span>
            <h1 className="mt-4 text-3xl font-extrabold text-[var(--primary)] sm:text-4xl">
              Free 7-Day Budget Planner
            </h1>
            <p className="mt-4 text-lg text-[var(--text-light)]">
              Not ready to commit? Try our free 7-day planner first. Track your spending for a week and see where your money actually goes.
            </p>
            <ul className="mt-6 space-y-3">
              {[
                "7 daily tracking pages",
                "Weekly overview & totals",
                "Expense category breakdown",
                "Print at home, or use on tablet",
                "No credit card required",
              ].map((item) => (
                <li key={item} className="flex items-start gap-3 text-[var(--text-light)]">
                  <span className="mt-0.5 text-[var(--success)]">&#10003;</span>
                  {item}
                </li>
              ))}
            </ul>
          </div>

          {/* Right — Form */}
          <div className="rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-8 shadow-sm">
            <h2 className="text-xl font-bold text-[var(--primary)]">Get your free planner</h2>
            <p className="mt-2 text-sm text-[var(--text-light)]">
              Enter your email and we&apos;ll send it straight to your inbox.
            </p>
            <form onSubmit={handleSubmit} className="mt-6 space-y-4">
              <div>
                <label htmlFor="email" className="block text-sm font-medium text-[var(--primary)]">
                  Email address
                </label>
                <input
                  id="email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  className="mt-1 w-full rounded-lg border border-[var(--card-border)] px-4 py-3 text-[var(--primary)] placeholder:text-[var(--text-light)] focus:border-[var(--accent)] focus:outline-none focus:ring-2 focus:ring-[var(--accent)]/20"
                />
              </div>
              <label className="flex items-start gap-3 cursor-pointer rounded-lg border border-[var(--card-border)] p-3 hover:bg-[var(--bg)] transition-colors">
                <input type="checkbox" checked={marketing} onChange={(e) => setMarketing(e.target.checked)} className="mt-0.5 h-4 w-4 rounded border-gray-300" />
                <div>
                  <span className="text-sm font-medium text-[var(--primary)]">Send me budget tips and updates</span>
                  <p className="text-xs text-[var(--text-light)]">We&apos;re releasing full planners soon. Be the first to know.</p>
                </div>
              </label>
              {error && <p className="text-sm text-red-500">{error}</p>}
              <button
                type="submit"
                disabled={sending}
                className="w-full rounded-lg bg-[var(--accent)] px-6 py-3 font-semibold text-white hover:opacity-90 transition-opacity disabled:opacity-50"
              >
                {sending ? "Sending..." : "Send Me the Free Planner"}
              </button>
            </form>
          </div>
        </div>
      </div>
    </>
  );
}
