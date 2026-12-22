import type { Metadata } from "next";
import FreePlannerForm from "@/components/FreePlannerForm";
import Image from "next/image";

export const metadata: Metadata = {
  title: "Free 7-day budget planner in rand | Rands and Sense",
  description: "Write down what you spend for one week and see where it goes. A free PDF planner to print or use on your tablet.",
  alternates: { canonical: "/free" },
};

export default function FreePlannerPage() {
  return (
    <section className="flex-1 overflow-hidden bg-r200">
      <div className="wrap grid items-center gap-12 py-14 lg:grid-cols-[1.2fr_1fr] lg:gap-20 lg:py-24">
        <div>
          <h1>Seven days.<br />Every rand.<br />Free.</h1>
          <p className="mb-8 mt-5 max-w-[46ch] text-xl leading-snug">Write down what you spend for one week, then look at the total. Most of the work is just seeing it on paper.</p>
          <FreePlannerForm />
        </div>
        <div>
          <div className="relative mx-auto max-w-[19rem] lg:max-w-[22rem]">
            <Image src="/images/brand/free-inside.png" alt="A blank daily page from the planner" width={800} height={1131} loading="eager" sizes="350px" className="h-auto w-full translate-x-5 rotate-3 rounded-md border-[2.5px] border-ink" />
            <Image src="/images/brand/free-cover.png" alt="Cover of the free 7-day planner" width={800} height={1131} priority sizes="350px" className="absolute inset-0 h-auto w-full -translate-x-4 -rotate-3 rounded-md border-[2.5px] border-ink" />
          </div>
          <ul className="mx-auto mt-10 max-w-[22rem] space-y-1.5 font-semibold">
            <li>A page for each of the 7 days</li>
            <li>One page to add up the week</li>
            <li>Prints on A4, or opens in GoodNotes, Notability and OneNote</li>
          </ul>
        </div>
      </div>
    </section>
  );
}
