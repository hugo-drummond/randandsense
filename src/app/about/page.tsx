import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "About — Rands and Sense",
  description: "The story behind Rands and Sense. Budget planners built by a South African, for South Africans.",
  alternates: { canonical: "/about" },
};

export default function AboutPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-16 sm:px-6 sm:py-24">
      <h1 className="text-4xl font-extrabold text-[var(--primary)]">About Rands and Sense</h1>

      <div className="mt-10 space-y-6 text-[var(--text-light)] leading-relaxed">
        <p>
          Hi, I&apos;m Liam. I started Rands and Sense because I was tired of budgeting tools that didn&apos;t work for South Africans.
        </p>
        <p>
          Every app I tried was in dollars. Every template assumed American tax brackets and tipping culture. None of them understood load-shedding anxiety, petrol price hikes, or the reality of making your salary stretch to the end of the month in Rands.
        </p>
        <p>
          So I built my own planner. A simple, printable PDF that worked on my iPad. I used it for a month and something clicked — I could actually see where my money was going. No fancy app, no subscription, just a daily habit of writing things down.
        </p>
        <p>
          I shared it with a few friends. Then a few more. They all said the same thing: &quot;Why doesn&apos;t something like this exist already?&quot;
        </p>
        <p>
          That&apos;s how Rands and Sense was born. Budget planners built in Rands, designed for South Africans, with no nonsense. They work on GoodNotes, Notability, OneNote, or you can print them at home. No internet required. No subscriptions. Just you, your planner, and your money.
        </p>
        <p>
          Whether you&apos;re trying to track your spending, pay off debt, or save for something big — there&apos;s a planner for you. And if you&apos;re not sure where to start, try the <Link href="/free" className="text-[var(--accent)] font-semibold hover:underline">free 7-day planner</Link> first.
        </p>
        <p className="font-semibold text-[var(--primary)]">Let&apos;s get your rands making sense.</p>
        <h2 className="mt-8 text-lg font-semibold text-[var(--primary)]">Our Company</h2>
        <p>
          Rands and Sense is a product of <strong>Drummond Holdings</strong>. Based in South Africa, Drummond Holdings builds digital tools that help everyday South Africans take control of their finances.
        </p>
      </div>

      <div className="mt-12 rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-8">
        <h2 className="text-xl font-bold text-[var(--primary)]">Follow along</h2>
        <p className="mt-2 text-sm text-[var(--text-light)]">
          Tips, templates, and money content for South Africans.
        </p>
        <div className="mt-4 flex gap-4">
          <a
            href="https://tiktok.com/@randandsense"
            target="_blank"
            rel="noopener noreferrer"
            className="rounded-lg bg-[var(--primary)] px-5 py-2.5 text-sm font-semibold text-white hover:opacity-90 transition-opacity"
          >
            TikTok
          </a>
          <a
            href="https://instagram.com/randandsense"
            target="_blank"
            rel="noopener noreferrer"
            className="rounded-lg border border-[var(--card-border)] px-5 py-2.5 text-sm font-semibold text-[var(--primary)] hover:bg-gray-50 transition-colors"
          >
            Instagram
          </a>
        </div>
      </div>
    </div>
  );
}
