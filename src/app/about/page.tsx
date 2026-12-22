import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { EMAIL } from "@/lib";

export const metadata: Metadata = {
  title: "About Rands and Sense",
  description: "Why we make budget planners in rand, built by a South African for South Africans.",
  alternates: { canonical: "/about" },
};

export default function AboutPage() {
  return (
    <>
      <section className="wrap grid gap-10 py-14 md:grid-cols-[1.7fr_1fr] lg:gap-20 lg:py-24">
        <div>
          <h1>Every app I tried was in dollars</h1>
          <div className="mt-8 max-w-[62ch] space-y-5 text-lg text-ink-soft">
            <p>Hi, I&apos;m Liam. I started Rands and Sense because the budgeting tools I found weren&apos;t made for people who live here. The templates assumed American tax and tipping. None of them had a line for petrol going up again, or for making a salary stretch to the end of the month.</p>
            <p>So I made my own planner, a simple PDF I could fill in on my iPad. I used it for a month and could finally see where my money was going. There was no clever app behind it. I was just writing things down every day.</p>
            <p>I shared it with a few friends, then a few more, and they asked why something like this didn&apos;t exist already.</p>
            <p>Now it does. The planners are in rand and work without internet once you&apos;ve downloaded them. You pay once, and there&apos;s nothing to cancel.</p>
          </div>
          <div className="mt-8 flex flex-wrap items-center gap-x-6 gap-y-4">
            <Link href="/free" className="btn btn-orange">Get the free 7-day planner</Link>
            <a href={`mailto:${EMAIL}`} className="link break-all">Email {EMAIL}</a>
          </div>
        </div>
        <Image src="/images/brand/him.webp" alt="A young man in a blue shirt smiling and holding a full pile of money" width={674} height={1450} loading="eager" sizes="260px" className="mx-auto h-auto w-44 md:w-64" />
      </section>
      <section className="bg-sky">
        <div className="wrap py-12">
          <h2 className="!text-2xl">Who runs it</h2>
          <p className="mt-2 max-w-[62ch] text-lg text-ink-soft">Rands and Sense belongs to Drummond Holdings, a South African company that makes digital money tools. We aren&apos;t financial advisers, and the planners are for keeping track rather than telling you where to invest.</p>
        </div>
      </section>
    </>
  );
}
