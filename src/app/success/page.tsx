"use client";

import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { getProduct } from "@/data/products";
import { EMAIL } from "@/lib";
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
    <div className="wrap max-w-[52rem] py-14 lg:py-20">
      <h1>Paid. Thank you.</h1>
      {email && (
        <p className="mt-5 text-xl leading-snug" role="status">
          {emailSent
            ? <>Your download links are in your inbox at <strong className="break-all">{email}</strong>.</>
            : emailError
              ? <>The email didn&apos;t send. Write to <a href={`mailto:${EMAIL}`} className="link break-all">{EMAIL}</a> and we&apos;ll send your files.</>
              : <>Sending your download links to <strong className="break-all">{email}</strong>.</>}
        </p>
      )}

      {/* Files are delivered by email as signed, expiring links. They are not
          linked directly here: a static URL would let anyone download a paid
          planner without buying it. */}
      <ul className="mt-8">
        {purchasedProducts.map((p) => (
          <li key={p!.slug} className="border-b-2 border-ink/15 py-4">
            <span className="text-lg font-bold">{p!.name}</span>
            <span className="block text-ink-soft">PDF{p!.pages ? `, ${p!.pages} pages` : ""}</span>
          </li>
        ))}
      </ul>

      <h2 className="mt-12 !text-2xl">What to do now</h2>
      <ol className="mt-3 list-decimal space-y-1.5 pl-6">
        <li>Open the email and save the PDF. The link stops working after 48 hours.</li>
        <li>Print it, or open it in GoodNotes, Notability or OneNote.</li>
        <li>Write down the first thing you spend today.</li>
      </ol>
      <p className="mt-6">No email? Look in spam, or write to <a href={`mailto:${EMAIL}`} className="link break-all">{EMAIL}</a>.</p>
      <Link href="/start" className="btn btn-orange mt-8">See how to start</Link>
    </div>
  );
}

export default function SuccessPage() {
  return (
    <Suspense fallback={<div className="flex min-h-[50vh] items-center justify-center">Loading your order</div>}>
      <SuccessContent />
    </Suspense>
  );
}
