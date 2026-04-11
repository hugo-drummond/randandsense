"use client";

import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { getProduct } from "@/data/products";
import { Suspense } from "react";

function SuccessContent() {
  const params = useSearchParams();
  const slug = params.get("product") || params.get("slugs")?.split(",")[0];
  const product = slug ? getProduct(slug) : null;
  const allSlugs = params.get("slugs")?.split(",") || (slug ? [slug] : []);
  const purchasedProducts = allSlugs.map(getProduct).filter(Boolean);

  return (
    <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6 sm:py-24 text-center">
      <div className="rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-10 shadow-sm">
        <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-[var(--success)]/10 text-4xl">
          &#10003;
        </div>
        <h1 className="mt-6 text-3xl font-bold text-[var(--primary)]">Payment Successful!</h1>
        {purchasedProducts.length > 1 ? (
          <div className="mt-4 text-lg text-[var(--text-light)]">
            <p>Thank you for purchasing:</p>
            <ul className="mt-2 space-y-1 font-semibold text-[var(--primary)]">
              {purchasedProducts.map((p) => <li key={p!.slug}>{p!.name}</li>)}
            </ul>
            <p className="mt-2">Check your email for the download links.</p>
          </div>
        ) : product ? (
          <p className="mt-4 text-lg text-[var(--text-light)]">
            Thank you for purchasing the <strong>{product.name}</strong>. Check your email for the download link.
          </p>
        ) : (
          <p className="mt-4 text-lg text-[var(--text-light)]">
            Thank you for your purchase! Check your email for the download link.
          </p>
        )}

        <div className="mt-8 rounded-xl bg-[var(--bg)] p-6">
          <h2 className="font-semibold text-[var(--primary)]">What happens next?</h2>
          <ul className="mt-4 space-y-3 text-left text-sm text-[var(--text-light)]">
            <li className="flex items-start gap-3">
              <span className="mt-0.5 text-[var(--success)]">&#10003;</span>
              Download link sent to your email (check spam if you don&apos;t see it)
            </li>
            <li className="flex items-start gap-3">
              <span className="mt-0.5 text-[var(--success)]">&#10003;</span>
              Open the PDF in GoodNotes, Notability, OneNote, or print it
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
