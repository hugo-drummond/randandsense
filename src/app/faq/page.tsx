import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "FAQ — Budget Planner Questions Answered | Rands and Sense",
  description: "Frequently asked questions about Rands and Sense budget planners. Formats, pricing, delivery, and more.",
  alternates: { canonical: "/faq" },
};

const faqs = [
  {
    q: "What format are the planners in?",
    a: "All planners are delivered as PDF files. You can use them digitally on iPad (GoodNotes, Notability), tablet, computer (OneNote), or print them at home.",
  },
  {
    q: "Can I use these on my phone?",
    a: "Yes! The PDFs work on any device. They're optimised for tablets and printing, but you can view and fill them in on your phone too.",
  },
  {
    q: "Are prices in South African Rands?",
    a: "Yes — all prices are in ZAR (South African Rands). No hidden fees, no dollar conversions, no surprises.",
  },
  {
    q: "How do I get my planner after purchase?",
    a: "After payment, you'll receive a download link via email instantly. No waiting, no shipping. You can download it as many times as you need.",
  },
  {
    q: "Can I print the planners?",
    a: "Absolutely. All planners are designed to look great on screen and on paper. Print at home on A4 paper for the best results.",
  },
  {
    q: "What apps work with these planners?",
    a: "GoodNotes, Notability, OneNote, Xodo, PDF Expert, and any other app that supports PDF annotation. They also work great printed out.",
  },
  {
    q: "Do you offer refunds?",
    a: "Because these are digital products, we can't offer refunds once downloaded. But if you're unsure, try our free 7-day planner first to see if it's right for you.",
  },
  {
    q: "Can I share my planner with someone else?",
    a: "Planners are licensed for personal use only. Please don't share or redistribute them. If someone you know wants one, send them our way!",
  },
  {
    q: "How is payment processed?",
    a: "We use Paystack, a trusted South African payment provider. You can pay with card, EFT, or bank transfer. All transactions are secure.",
  },
];

export default function FAQPage() {
  const schema = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: faqs.map((f) => ({
      "@type": "Question",
      name: f.q,
      acceptedAnswer: { "@type": "Answer", text: f.a },
    })),
  };

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(schema) }}
      />
      <div className="mx-auto max-w-3xl px-4 py-16 sm:px-6 sm:py-24">
        <h1 className="text-4xl font-extrabold text-[var(--primary)]">Frequently Asked Questions</h1>
        <p className="mt-4 text-[var(--text-light)]">
          Everything you need to know about Rands and Sense budget planners.
        </p>

        <div className="mt-12 space-y-8">
          {faqs.map((f) => (
            <div key={f.q} className="rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-6">
              <h2 className="text-lg font-bold text-[var(--primary)]">{f.q}</h2>
              <p className="mt-2 text-[var(--text-light)]">{f.a}</p>
            </div>
          ))}
        </div>

        <div className="mt-12 rounded-2xl bg-[var(--primary)] p-8 text-center text-white">
          <h2 className="text-xl font-bold">Still have questions?</h2>
          <p className="mt-2 text-gray-300">
            Send us a message on WhatsApp or DM us on Instagram{" "}
            <a href="https://instagram.com/randandsense" target="_blank" rel="noopener noreferrer" className="underline hover:text-white">
              @randandsense
            </a>
          </p>
          <Link
            href="/free"
            className="mt-6 inline-block rounded-lg bg-[var(--accent)] px-6 py-3 font-semibold text-white hover:opacity-90 transition-opacity"
          >
            Try the Free Planner
          </Link>
        </div>
      </div>
    </>
  );
}
