"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import PlannerCover from "@/components/PlannerCover";
import { getProduct } from "@/data/products";
import { getQuizResult, quizQuestions } from "@/data/quiz";

export default function QuizPage() {
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const heading = useRef<HTMLHeadingElement>(null);
  const moved = useRef(false);

  // Move focus to the new question so keyboard and screen reader users land on it.
  useEffect(() => {
    if (moved.current) heading.current?.focus();
  }, [step]);

  const go = (n: number) => { moved.current = true; setStep(n); };
  const total = quizQuestions.length;

  if (step >= total) {
    const result = getQuizResult(answers);
    const product = getProduct(result.recommendedSlug);
    return (
      <section className="flex-1 bg-sky">
        <div className="wrap grid items-center gap-10 py-14 md:grid-cols-[minmax(0,18rem)_1fr] lg:gap-20 lg:py-24">
          <PlannerCover slug={result.recommendedSlug} className="mx-auto w-52 md:w-full" />
          <div>
            <h1 ref={heading} tabIndex={-1} className="!text-[clamp(2.2rem,1.5rem+2.6vw,3.6rem)] outline-none">{result.title}</h1>
            <p className="mt-4 max-w-[56ch] text-lg text-ink-soft">{result.description}</p>
            {product?.comingSoon && <p className="mt-4 max-w-[56ch] text-lg">It isn&apos;t on sale yet, so begin with the free 7-day planner. It uses the same daily pages.</p>}
            <div className="mt-7 flex flex-wrap items-center gap-x-6 gap-y-4">
              {product?.comingSoon && <Link href="/free" className="btn btn-orange">Get the free 7-day planner</Link>}
              <Link href={`/products/${result.recommendedSlug}`} className={product?.comingSoon ? "link" : "btn btn-orange"}>Look at the {result.recommendedName}</Link>
              <button onClick={() => { setAnswers({}); go(0); }} className="link">Start again</button>
            </div>
          </div>
        </div>
      </section>
    );
  }

  const q = quizQuestions[step];
  return (
    <section className="flex-1 bg-sky">
      <div className="wrap max-w-[52rem] py-14 lg:py-20">
        <div className="flex items-center justify-between gap-4">
          <p className="font-bold">Question {step + 1} of {total}</p>
          {step > 0 && <button onClick={() => go(step - 1)} className="link">Back</button>}
        </div>
        <div className="mt-3 flex gap-1.5" aria-hidden="true">
          {quizQuestions.map((_, i) => <span key={i} className={`h-3 flex-1 rounded-[3px] border-2 border-ink ${i <= step ? "bg-r200" : "bg-white"}`} />)}
        </div>
        <h1 ref={heading} tabIndex={-1} className="mt-10 !text-[clamp(1.9rem,1.4rem+2.2vw,3.2rem)] outline-none">{q.question}</h1>
        <div className="mt-8 grid gap-3">
          {q.options.map((o) => (
            <button key={o.value} onClick={() => { setAnswers({ ...answers, [q.id]: o.value }); go(step + 1); }}
              className={`min-h-[3.75rem] rounded-[0.6rem] border-[2.5px] border-ink px-5 py-3 text-left text-lg font-semibold leading-snug hover:bg-r200 ${answers[q.id] === o.value ? "bg-r200" : "bg-white"}`}>
              {o.label}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
