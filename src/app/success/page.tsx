"use client";

import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { getProduct } from "@/data/products";
import { Suspense, useEffect, useState } from "react";

function SuccessContent() {
  const params = useSearchParams();
  const slug = params.get("product") || params.get("slugs")?.split(",")[0];
  const product = slug ? getProduct(slug) : null;
  const allSlugs = params.get("slugs")?.split(",") || (slug ? [slug] : []);
  const purchasedProducts = allSlugs.map(getProduct).filter(Boolean);
  const email = params.get("email") || "";
  const [emailSent, setEmailSent] = useState(false);
  const [emailError, setEmailError] = useState(false);

  // Send download email on mount
  useEffect(() => {
    if (!email || allSlugs.length === 0 || emailSent) return;
    fetch("/api/send-download", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, slugs: allSlugs.join(",") }),
    })
      .then((r) => r.json())
      .then((d) => {
        if (d.success) setEmailSent(true);
        else setEmailError(true);
      })
      .catch(() => setEmailError(true));
  }, []);

  return (
    <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6 sm:py-24 text-center">
      <div className="rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-10 shadow-sm">
        <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-[var(--success)]/10 text-4xl">
          &#10003;
        </div>
        <h1 className="mt-6 text-3xl font-bold text-[var(--primary)]">Payment Successful!</h1>

        {email && (
          <p className="mt-2 text-sm text-[var(--text-light)]">
            {emailSent
              ? `Download links sent to ${email}`
              : emailError
                ? "We couldn't send your email — message us on WhatsApp and we'll send your files straight away"
                : `Sending download links to ${email}...`}
          </p>
        )}

        {/* Files are delivered by email as signed, expiring links. They are not
            linked directly here: a static URL would let anyone download a paid
            planner without buying it. */}
        <div className="mt-6 space-y-3">
          {purchasedProducts.map((p) => (
            <div
              key={p!.slug}
              className="flex items-center justify-between rounded-xl border border-[var(--card-border)] bg-white px-5 py-4 text-left"
            >
              <div>
                <p className="font-semibold text-[var(--primary)]">{p!.name}</p>
                <p className="text-xs text-[var(--text-light)]">PDF · {p!.pages} pages</p>
              </div>
              <span className="rounded-lg bg-[var(--success)]/10 px-4 py-2 text-sm font-bold text-[var(--success)]">
                Emailed
              </span>
            </div>
          ))}
        </div>

        <p className="mt-4 text-xs text-[var(--text-light)]">
          Your download links are valid for 48 hours. Can&apos;t find the email? Check your spam folder or{" "}
          <a href="https://wa.me/27615295698" className="underline">WhatsApp us</a>.
        </p>

        <div className="mt-8 rounded-xl bg-[var(--bg)] p-6">
          <h2 className="font-semibold text-[var(--primary)]">What to do next</h2>
          <ul className="mt-4 space-y-3 text-left text-sm text-[var(--text-light)]">
            <li className="flex items-start gap-3">
              <span className="mt-0.5 text-[var(--success)]">&#10003;</span>
              Download your PDF{purchasedProducts.length > 1 ? "s" : ""} above
            </li>
            <li className="flex items-start gap-3">
              <span className="mt-0.5 text-[var(--success)]">&#10003;</span>
              Open in GoodNotes, Notability, OneNote, or print it
            </li>
            <li className="flex items-start gap-3">
              <span className="mt-0.5 text-[var(--success)]">&#10003;</span>
              Start tracking your budget today
            </li>
          </ul>
        </div>

        <div className="mt-8 flex flex-col gap-4 sm:flex-row sm:justify-center">
          <Link
            href="/products"
            className="rounded-lg bg-[var(--accent)] px-6 py-3 font-semibold text-white hover:opacity-90 transition-opacity"
          >
            Browse More Planners
          </Link>
          <Link
            href="/"
            className="rounded-lg border border-[var(--card-border)] px-6 py-3 font-semibold text-[var(--primary)] hover:bg-gray-50 transition-colors"
          >
            Back to Home
          </Link>
        </div>
      </div>
    </div>
  );
}

export default function SuccessPage() {
  return (
    <Suspense fallback={<div className="flex min-h-[50vh] items-center justify-center">Loading...</div>}>
      <SuccessContent />
    </Suspense>
  );
}
