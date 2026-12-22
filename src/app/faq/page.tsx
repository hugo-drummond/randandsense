import type { Metadata } from "next";
import { EMAIL } from "@/lib";

export const metadata: Metadata = {
  title: "Questions about our budget planners | Rands and Sense",
  description: "Frequently asked questions about Rands and Sense budget planners. Formats, pricing, delivery, and more.",
  alternates: { canonical: "/faq" },
};

const faqs = [
  { q: "What do I get?", a: "A PDF. Print it on A4, or open it in GoodNotes, Notability, OneNote, Xodo, PDF Expert or any app that lets you write on a PDF." },
  { q: "Can I use it on my phone?", a: "Yes, but the pages are made for paper and tablets. On a phone you'll be zooming in to write." },
  { q: "When can I buy the full planners?", a: "They aren't on sale yet. Get the free 7-day planner and tick the box, and we'll email you when they are." },
  { q: "Are the prices in rand?", a: "Yes. The price you see is what you pay, once. There's no subscription." },
  { q: "How will I get my planner after I pay?", a: "By email, straight after payment. The download link works for 48 hours, so save the file when it arrives." },
  { q: "How do I pay?", a: "By card, through Yoco. We never see your card details." },
  { q: "Can I get a refund?", a: "Yes, within 7 days, as long as you haven't downloaded the file. If you aren't sure, try the free 7-day planner first." },
  { q: "Can I share it with someone else?", a: "Each planner is for one household. You can print as many copies as you need for yourself, but please don't pass the file on." },
  { q: "I don't get paid on the 25th. Will it still work?", a: "Yes. Start on whatever day your money comes in, and count to the next one." },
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
      <div className="wrap max-w-[60rem] py-14 lg:py-20">
        <h1>Questions</h1>
        <div className="mt-10">
          {faqs.map((f) => (
            <details key={f.q} className="group border-b-2 border-ink/15">
              <summary className="flex cursor-pointer list-none items-center justify-between gap-6 py-5 text-xl font-bold leading-snug [&::-webkit-details-marker]:hidden">
                {f.q}
                <svg viewBox="0 0 24 24" className="h-6 w-6 shrink-0 transition-transform group-open:rotate-180" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M5 9l7 7 7-7" /></svg>
              </summary>
              <p className="max-w-[64ch] pb-6 text-lg text-ink-soft">{f.a}</p>
            </details>
          ))}
        </div>
      </div>
      <section className="bg-sky">
        <div className="wrap max-w-[60rem] py-12">
          <h2 className="!text-3xl">Still stuck?</h2>
          <p className="mt-3 text-lg">Email <a href={`mailto:${EMAIL}`} className="link break-all">{EMAIL}</a> and we&apos;ll help.</p>
        </div>
      </section>
    </>
  );
}
