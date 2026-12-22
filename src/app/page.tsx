import Image from "next/image";
import Link from "next/link";
import DailyNumber from "@/components/DailyNumber";
import FreePlannerForm from "@/components/FreePlannerForm";
import PlannerCover from "@/components/PlannerCover";
import ProductCard from "@/components/ProductCard";
import { getProduct, type Product } from "@/data/products";

const month = [
  { when: "The 25th", what: "Take off what's spoken for", how: "Rent, debit orders, school fees. Write them down before you spend anything.", color: "bg-r200" },
  { when: "The 26th", what: "Move your savings", how: "Pay yourself while the money is still there. Even R100 counts.", color: "bg-r10" },
  { when: "Every day", what: "Write down what you spend", how: "Two minutes with your coffee. Airtime and a cooldrink go in too.", color: "bg-r100" },
  { when: "The 10th", what: "Work out your number again", how: "Divide what's left by the days to go. Now the second half has a plan.", color: "bg-r50" },
  { when: "The 24th", what: "Look back for five minutes", how: "Find the one thing you'd rather not pay for again, and change only that.", color: "bg-r20" },
];

export default function Home() {
  const shelf = ["debt-snowball-tracker", "50-30-20-planner", "savings-goal-tracker", "complete-finance-bundle"].map(getProduct) as Product[];
  return (
    <>
      <section className="overflow-hidden bg-r200">
        <div className="relative mx-auto max-w-[100rem] lg:min-h-[38rem]">
          <div className="wrap relative z-10 pb-6 pt-12 sm:pt-16 lg:py-24">
            <div className="lg:max-w-[35rem]">
              <h1>Make your money last until the 25th</h1>
              <p className="mt-5 max-w-[36ch] text-xl leading-snug">Budget planners in rand that run from payday to payday, so you know what you can spend today.</p>
              <div className="mt-8 flex flex-col gap-4 sm:flex-row sm:items-center sm:gap-6">
                <Link href="/free" className="btn btn-ink">Get the free 7-day planner</Link>
                <Link href="/start" className="link self-start !decoration-ink sm:self-auto">See how to start</Link>
              </div>
            </div>
          </div>
          <Image src="/images/brand/hero.webp" alt="A young man walks along smiling with a tall pile of money while a long suited arm reaches in to take some" width={1697} height={1445} priority sizes="(max-width: 1024px) 100vw, 760px" className="ml-auto h-auto w-[94%] max-w-[36rem] lg:absolute lg:bottom-0 lg:right-0 lg:w-[47vw] lg:max-w-[46rem]" />
        </div>
      </section>

      <section className="wrap grid items-center gap-10 py-20 md:grid-cols-[1fr_1.5fr] lg:gap-20 lg:py-28">
        <Image src="/images/brand/broke.webp" alt="The same man later in the month, frowning at the two notes he has left" width={661} height={1422} sizes="240px" className="order-last mx-auto h-auto w-40 md:order-none md:w-60" />
        <div>
          <h2>It never goes in one big spend</h2>
          <div className="mt-5 max-w-[58ch] space-y-4 text-lg text-ink-soft">
            <p>It goes in R89s and R45s. A debit order you forgot about. Data. A bank fee that comes off every month without asking.</p>
            <p>Most budgets also start on the 1st, and if you&apos;re paid on the 25th that&apos;s already a week late. So ours run from one payday to the next, in rand, with the costs you actually have.</p>
          </div>
          <Link href="/about" className="link mt-6 inline-block">Why we made them</Link>
        </div>
      </section>

      <section className="wrap pb-20 lg:pb-28" id="daily-number">
        <h2 className="max-w-[18ch]">What can you spend today?</h2>
        <p className="mb-8 mt-3 max-w-[60ch] text-lg text-ink-soft">Change the numbers to yours. Nothing you type here is saved or sent anywhere.</p>
        <DailyNumber />
      </section>

      <section className="bg-r100 text-white">
        <div className="wrap py-20 lg:py-28">
          <h2>The 25 to 25 plan</h2>
          <p className="mt-3 max-w-[56ch] text-lg text-white/90">Five things to do between one payday and the next. If you&apos;re paid on another day, shift the dates.</p>
          <ol className="mt-12 grid gap-y-9 lg:grid-cols-5">
            {month.map((m, i) => (
              <li key={m.when} className="relative border-l-4 border-white/35 pl-6 lg:border-l-0 lg:border-t-4 lg:pl-0 lg:pr-6 lg:pt-8">
                <span className={`absolute -left-[13px] top-1 h-[22px] w-[22px] rounded-full border-[3px] border-white lg:-top-[13px] lg:left-0 ${m.color} ${i === 2 ? "!bg-ink" : ""}`} aria-hidden="true" />
                <p className="font-display text-2xl leading-none">{m.when}</p>
                <h3 className="mt-3 font-sans !text-lg !font-bold">{m.what}</h3>
                <p className="mt-1 max-w-[42ch] text-white/90">{m.how}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section className="wrap py-20 lg:py-28">
        <div className="grid items-center gap-10 md:grid-cols-[minmax(0,17rem)_1fr] lg:gap-20">
          <PlannerCover slug="30-day-budget-tracker" className="mx-auto w-56 md:w-full" />
          <div>
            <h2>One month, every rand written down</h2>
            <p className="mt-4 max-w-[54ch] text-lg text-ink-soft">The 30-day budget tracker is where most people should begin. One page a day, a page for your goals and a look back at the end. After a month you&apos;ll know where it goes, because you wrote it down.</p>
            <p className="mt-4 text-lg font-bold">R25 for 36 pages. Coming soon.</p>
            <div className="mt-6 flex flex-wrap items-center gap-x-6 gap-y-4">
              <Link href="/products/30-day-budget-tracker" className="btn btn-orange">Look inside</Link>
              <Link href="/free" className="link">Try 7 days for free</Link>
            </div>
          </div>
        </div>
        <div className="mt-20 flex flex-wrap items-end justify-between gap-4 border-t-[2.5px] border-ink pt-8">
          <h2 className="!text-3xl">Or start with the thing that hurts</h2>
          <Link href="/products" className="link">See all the planners</Link>
        </div>
        <div className="mt-8 grid grid-cols-2 gap-x-5 gap-y-10 lg:grid-cols-4 lg:gap-x-8">
          {shelf.map((p) => <ProductCard key={p.slug} product={p} />)}
        </div>
      </section>

      <section className="overflow-hidden bg-r200" id="free">
        <div className="wrap grid items-end gap-8 pt-16 lg:grid-cols-[1.15fr_1fr] lg:pt-20">
          <div className="lg:pb-20">
            <h2>Start with seven days, for free</h2>
            <p className="mb-7 mt-4 max-w-[50ch] text-lg">Write down what you spend for one week. We&apos;ll email you the planner as a PDF to print or open on your tablet.</p>
            <FreePlannerForm />
          </div>
          <Image src="/images/brand/pair.webp" alt="A woman and a man walking together, each carrying a full pile of money" width={1617} height={1488} sizes="(max-width: 1024px) 90vw, 520px" className="mx-auto h-auto w-full max-w-md lg:max-w-none" />
        </div>
      </section>
    </>
  );
}
