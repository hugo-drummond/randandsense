"use client";

import { useId, useRef } from "react";

export default function CheckoutModal({ slug, slugs, displayPrice }: { slug?: string; slugs?: string; displayPrice: string }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const id = useId();

  return (
    <>
      <button type="button" onClick={() => dialog.current?.showModal()} className="btn btn-orange w-full">Buy for {displayPrice}</button>
      <dialog ref={dialog} aria-labelledby={`${id}-t`} onClick={(e) => { if (e.target === dialog.current) dialog.current?.close(); }}
        className="m-auto w-[min(28rem,calc(100vw-2rem))] rounded-2xl border-[2.5px] border-ink bg-white p-0 text-ink backdrop:bg-ink/60">
        <div className="p-6">
          <h2 id={`${id}-t`} className="!text-2xl">Where should we send it?</h2>
          <p className="mt-2 text-ink-soft">We&apos;ll email the download link here once you&apos;ve paid.</p>
          <form action="/api/checkout" method="POST" className="mt-5">
            {slug && <input type="hidden" name="slug" value={slug} />}
            {slugs && <input type="hidden" name="slugs" value={slugs} />}
            <label htmlFor={`${id}-e`} className="block font-bold">Your email address</label>
            <input id={`${id}-e`} type="email" name="email" required autoComplete="email" placeholder="you@example.com" className="field mt-2" />
            <label className="mt-4 flex cursor-pointer items-start gap-3 leading-snug">
              <input type="checkbox" name="marketing" value="yes" className="mt-0.5 h-5 w-5 shrink-0 accent-ink" />
              <span>Also email me budget tips. I can unsubscribe at any time.</span>
            </label>
            <button type="submit" className="btn btn-orange mt-6 w-full">Pay {displayPrice} with Yoco</button>
          </form>
          <button type="button" onClick={() => dialog.current?.close()} className="link mt-4">Cancel</button>
        </div>
      </dialog>
    </>
  );
}
