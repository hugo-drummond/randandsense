import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Free 7-Day Budget Planner (PDF) — Rands and Sense",
  description: "Download your free 7-day budget planner. No credit card, no app, just a PDF. See where your money goes in one week. Made for South Africans.",
  alternates: { canonical: "/free" },
};

export default function FreeLayout({ children }: { children: React.ReactNode }) {
  return children;
}
