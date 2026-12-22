import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { SOCIALS } from "@/lib";

export const metadata: Metadata = {
  title: "Start here: how to budget from payday to payday | Rands and Sense",
  description: "Five steps to start budgeting in rand, in order. The first four are free.",
  alternates: { canonical: "/start" },
};

const steps = [
  { t: "Work out your daily number", d: "Put in your pay, your debit orders and your savings. You'll see what you can spend today. It takes a minute.", cta: "Work it out", href: "/#daily-number" },
  { t: "Write down one week", d: "Get the free 7-day planner and fill in every spend, even the R12 ones. Don't try to cut anything yet. You're only looking.", cta: "Get the free planner", href: "/free" },
  { t: "Find your one leak", d: "Add up the week. There's usually one thing you didn't expect, like takeaways, data or a subscription. Change that one and leave the rest alone.", cta: null, href: "" },
  { t: "Watch how other people lose it", d: "Our short videos show where the money goes, from bank fees to store accounts, in under a minute each.", cta: "Watch on TikTok", href: SOCIALS[0].href },
  { t: "Pick the planner for your problem", d: "Debt, saving, two people sharing one house, or making NSFAS last. Four questions will point you to the right one.", cta: "Take the quiz", href: "/quiz" },
];

export default function StartPage() {
  return (
    <>
      <section className="overflow-hidden bg-sky">
        <div className="wrap grid items-end gap-6 pt-14 md:grid-cols-[1.6fr_1fr] lg:pt-20">
          <div className="pb-4 md:pb-20">
            <h1>Start here</h1>
            <p className="mt-5 max-w-[42ch] text-xl leading-snug">Five steps, in order. The first four are free, and you can do the first one before your kettle boils.</p>
          </div>
          <Image src="/images/brand/her.webp" alt="A woman in a yellow top smiling and holding a full pile of money" width={685} height={1541} priority sizes="200px" className="mx-auto -mb-24 h-auto w-40 md:-mb-32 md:w-52" />
        </div>
      </section>
      <ol className="wrap max-w-[60rem] py-10 lg:py-16">
        {steps.map((s, i) => (
          <li key={s.t} className="grid grid-cols-[2.6rem_1fr] gap-x-4 border-b-2 border-ink/15 py-9 last:border-0 sm:grid-cols-[5rem_1fr]">
            <span className="font-display text-4xl leading-none text-r100 sm:text-6xl" aria-hidden="true">{i + 1}</span>
            <div>
              <h2 className="!text-2xl sm:!text-3xl">{s.t}</h2>
              <p className="mt-2 max-w-[58ch] text-lg text-ink-soft">{s.d}</p>
              {s.cta && (s.href.startsWith("http")
                ? <a href={s.href} target="_blank" rel="noopener noreferrer" className="link mt-4 inline-block">{s.cta}</a>
                : <Link href={s.href} className="link mt-4 inline-block">{s.cta}</Link>)}
            </div>
          </li>
        ))}
      </ol>
    </>
  );
}
