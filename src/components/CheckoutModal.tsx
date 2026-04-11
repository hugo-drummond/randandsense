"use client";

import { useState } from "react";

export default function CheckoutModal({ slug, slugs, displayPrice }: { slug?: string; slugs?: string; displayPrice: string }) {
  const [open, setOpen] = useState(false);

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="w-full rounded-xl bg-[var(--accent)] px-6 py-3 text-base font-bold text-white shadow-lg transition-opacity hover:opacity-90"
      >
        Buy Now
      </button>

      {open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4" onClick={() => setOpen(false)}>
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-bold text-[var(--primary)]">Almost there!</h2>
            <p className="mt-1 text-sm text-[var(--text-light)]">Enter your email so we can send you the download link.</p>

            <form action="/api/checkout" method="POST" className="mt-5 space-y-4">
              {slug && <input type="hidden" name="slug" value={slug} />}
              {slugs && <input type="hidden" name="slugs" value={slugs} />}

              <div>
                <label htmlFor="checkout-email" className="block text-sm font-medium text-[var(--primary)]">Email address</label>
                <input
                  id="checkout-email"
                  type="email"
                  name="email"
                  required
                  autoFocus
                  placeholder="you@example.com"
                  className="mt-1 w-full rounded-lg border border-[var(--card-border)] px-4 py-3 text-sm text-[var(--text)] placeholder:text-[var(--text-light)] focus:border-[var(--primary)] focus:outline-none"
                />
              </div>

              <label className="flex items-start gap-3 cursor-pointer rounded-lg border border-[var(--card-border)] p-3 hover:bg-[var(--bg)] transition-colors">
                <input type="checkbox" name="marketing" value="yes" className="mt-0.5 h-4 w-4 rounded border-gray-300" />
                <div>
                  <span className="text-sm font-medium text-[var(--primary)]">Send me budget tips</span>
                  <p className="text-xs text-[var(--text-light)]">Free money-saving tips and offers. Unsubscribe anytime.</p>
                </div>
              </label>

              <button
                type="submit"
                className="w-full rounded-xl bg-[var(--accent)] px-6 py-3 text-base font-bold text-white shadow-lg transition-opacity hover:opacity-90"
              >
                Pay {displayPrice}
              </button>

              <p className="text-center text-xs text-[var(--text-light)]">
                Secure payment via Yoco · Instant download
              </p>
            </form>

            <button onClick={() => setOpen(false)} className="absolute right-4 top-4 text-[var(--text-light)] hover:text-[var(--primary)]">
              <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
            </button>
          </div>
        </div>
      )}
    </>
  );
}
