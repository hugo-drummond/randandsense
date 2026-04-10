"use client";

import { useState } from "react";
import Link from "next/link";
import { quizQuestions, getQuizResult } from "@/data/quiz";
import type { QuizResult } from "@/data/quiz";

export default function QuizPage() {
  const [current, setCurrent] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [result, setResult] = useState<QuizResult | null>(null);

  const question = quizQuestions[current];

  function handleAnswer(value: string) {
    const updated = { ...answers, [question.id]: value };
    setAnswers(updated);

    if (current < quizQuestions.length - 1) {
      setCurrent(current + 1);
    } else {
      setResult(getQuizResult(updated));
    }
  }

  function restart() {
    setCurrent(0);
    setAnswers({});
    setResult(null);
  }

  if (result) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6 sm:py-24">
        <div className="rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-8 text-center shadow-sm">
          <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-[var(--success)]/10 text-3xl">
            &#10003;
          </div>
          <h1 className="mt-6 text-2xl font-bold text-[var(--primary)]">{result.title}</h1>
          <p className="mt-4 text-[var(--text-light)]">{result.description}</p>
          <div className="mt-8 flex flex-col gap-4 sm:flex-row sm:justify-center">
            <Link
              href={`/products/${result.recommendedSlug}`}
              className="rounded-lg bg-[var(--accent)] px-6 py-3 font-semibold text-white hover:opacity-90 transition-opacity"
            >
              View {result.recommendedName}
            </Link>
            <button
              onClick={restart}
              className="rounded-lg border border-[var(--card-border)] px-6 py-3 font-semibold text-[var(--primary)] hover:bg-gray-50 transition-colors"
            >
              Retake Quiz
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-16 sm:px-6 sm:py-24">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-[var(--primary)]">Find Your Perfect Planner</h1>
        <p className="mt-3 text-[var(--text-light)]">Answer 4 quick questions and we&apos;ll recommend the right one for you.</p>
      </div>

      {/* Progress */}
      <div className="mt-10 flex gap-2">
        {quizQuestions.map((_, i) => (
          <div
            key={i}
            className={`h-2 flex-1 rounded-full transition-colors ${
              i <= current ? "bg-[var(--accent)]" : "bg-[var(--card-border)]"
            }`}
          />
        ))}
      </div>

      {/* Question */}
      <div className="mt-10 rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-8 shadow-sm">
        <p className="text-sm font-medium text-[var(--text-light)]">
          Question {current + 1} of {quizQuestions.length}
        </p>
        <h2 className="mt-2 text-xl font-bold text-[var(--primary)]">{question.question}</h2>
        <div className="mt-6 space-y-3">
          {question.options.map((opt) => (
            <button
              key={opt.value}
              onClick={() => handleAnswer(opt.value)}
              className="w-full rounded-xl border border-[var(--card-border)] px-5 py-4 text-left font-medium text-[var(--primary)] transition-colors hover:border-[var(--accent)] hover:bg-[var(--accent)]/5"
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
