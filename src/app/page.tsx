import Link from "next/link";
import ProductCard from "@/components/ProductCard";
import { products } from "@/data/products";

const faqs = [
  { q: "What format are the planners in?", a: "All planners are delivered as PDF files. Use them digitally on iPad (GoodNotes, Notability), tablet, computer (OneNote), or print them at home." },
  { q: "Can I use these on my phone?", a: "Yes! The PDFs work on any device. They're optimised for tablets and printing, but you can view and fill them in on your phone too." },
  { q: "Are prices in South African Rands?", a: "Yes — all prices are in ZAR. No hidden fees, no dollar conversions, no surprises." },
];

export default function Home() {
  // Show 4 curated products on homepage
  const heroSlugs = ["30-day-budget-tracker", "debt-snowball-tracker", "50-30-20-planner", "ultimate-finance-bundle"];
  const featured = heroSlugs.map(s => products.find(p => p.slug === s)).filter(Boolean) as typeof products;
  return (
    <>
      {/* Hero */}
      <section className="bg-[var(--bg)]">
        <div className="mx-auto max-w-7xl px-4 py-20 sm:px-6 sm:py-28 text-center">
          <h1 className="text-4xl font-extrabold tracking-tight text-[var(--primary)] sm:text-5xl md:text-6xl">
            Budget Planners for <span className="text-[var(--accent)]">South Africans</span>
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-[var(--text-light)]">
            Budget planners and trackers in Rands. Print at home or use on your tablet. No apps. No subscriptions. Just you and your money.
          </p>
          <div className="mt-8">
            <Link href="/quiz" className="inline-block rounded-lg bg-[var(--accent)] px-10 py-4 text-lg font-semibold text-white hover:opacity-90 transition-opacity shadow-lg">
              Find Your Planner — 2 Min Quiz
            </Link>
          </div>
          <p className="mt-4 text-sm text-[var(--text-light)]">
            or <Link href="/free" className="font-semibold text-[var(--accent)] hover:underline">get the free 7-day planner</Link>
          </p>
        </div>
      </section>

      {/* Works With */}
      <section className="border-b border-[var(--card-border)] bg-[var(--card)] py-8">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <p className="text-center text-sm font-medium text-[var(--text-light)]">
            <span className="font-semibold text-[var(--primary)]">Print at Home</span> &middot;{" "}
            <span className="font-semibold text-[var(--primary)]">GoodNotes</span> &middot;{" "}
            <span className="font-semibold text-[var(--primary)]">Notability</span> &middot;{" "}
            <span className="font-semibold text-[var(--primary)]">OneNote</span>
          </p>
        </div>
      </section>

      {/* Featured Products */}
      <section className="py-16 sm:py-24">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <h2 className="text-center text-3xl font-bold text-[var(--primary)]">Popular Planners</h2>
          <p className="mx-auto mt-3 max-w-xl text-center text-[var(--text-light)]">
            Simple, practical tools to help you budget, save, and pay off debt — all in Rands.
          </p>
          <div className="mt-12 grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
            {featured.map((p, i) => (
              <ProductCard key={p.slug} product={p} index={i} priority={i === 0} />
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="bg-[var(--card)] py-16 sm:py-24">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <h2 className="text-center text-3xl font-bold text-[var(--primary)]">How It Works</h2>
          <div className="mt-12 grid gap-8 sm:grid-cols-3">
            {[
              { step: "1", title: "Choose your planner", desc: "Pick the planner that fits your needs — budgeting, debt payoff, or the full bundle." },
              { step: "2", title: "Download instantly", desc: "Get your PDF delivered to your inbox straight away. No waiting, no shipping." },
              { step: "3", title: "Start tracking", desc: "Open in GoodNotes, OneNote, or print it out. Fill it in daily and watch your finances improve." },
            ].map((s) => (
              <div key={s.step} className="text-center">
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-[var(--accent)] text-xl font-bold text-white">
                  {s.step}
                </div>
                <h3 className="mt-4 text-lg font-bold text-[var(--primary)]">{s.title}</h3>
                <p className="mt-2 text-sm text-[var(--text-light)]">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Quiz CTA */}
      <section className="py-16 sm:py-24">
        <div className="mx-auto max-w-3xl px-4 text-center sm:px-6">
          <h2 className="text-3xl font-bold text-[var(--primary)]">Not sure where to start?</h2>
          <p className="mt-4 text-lg text-[var(--text-light)]">
            Take our 60-second quiz and we&apos;ll recommend the right planner for your situation.
          </p>
          <Link href="/quiz" className="mt-8 inline-block rounded-lg bg-[var(--accent)] px-8 py-3 text-lg font-semibold text-white hover:opacity-90 transition-opacity">
            Take the Quiz
          </Link>
        </div>
      </section>

      {/* FAQ Preview */}
      <section className="bg-[var(--card)] py-16 sm:py-24">
        <div className="mx-auto max-w-3xl px-4 sm:px-6">
          <h2 className="text-center text-3xl font-bold text-[var(--primary)]">Quick Questions</h2>
          <div className="mt-10 space-y-6">
            {faqs.map((f) => (
              <div key={f.q}>
                <h3 className="font-semibold text-[var(--primary)]">{f.q}</h3>
                <p className="mt-1 text-sm text-[var(--text-light)]">{f.a}</p>
              </div>
            ))}
          </div>
          <div className="mt-8 text-center">
            <Link href="/faq" className="text-[var(--accent)] font-semibold hover:underline">See all FAQs &rarr;</Link>
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="bg-[var(--primary)] py-16 sm:py-24 text-white text-center">
        <div className="mx-auto max-w-3xl px-4 sm:px-6">
          <h2 className="text-3xl font-bold">Ready to get your money sorted?</h2>
          <p className="mt-4 text-lg text-gray-300">
            Stop guessing where your money goes. Start tracking it today.
          </p>
          <div className="mt-8 flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
            <Link href="/quiz" className="rounded-lg bg-[var(--accent)] px-8 py-3 text-lg font-semibold text-white hover:opacity-90 transition-opacity">
              Take the Quiz
            </Link>
            <Link href="/free" className="rounded-lg border-2 border-white/30 px-8 py-3 text-lg font-semibold text-white hover:bg-white/10 transition-colors">
              Try Free Planner
            </Link>
          </div>
        </div>
      </section>
    </>
  );
}
