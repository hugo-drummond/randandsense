"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { useBasket } from "@/context/BasketContext";
import Logo from "@/components/Logo";

const nav = [
  { label: "Start here", href: "/start" },
  { label: "Planners", href: "/products" },
  { label: "Quiz", href: "/quiz" },
  { label: "About", href: "/about" },
  { label: "Questions", href: "/faq" },
];

function Basket({ count }: { count: number }) {
  return (
    <Link href="/basket" className="relative flex h-11 w-11 items-center justify-center" aria-label={`Basket, ${count} ${count === 1 ? "item" : "items"}`}>
      <svg className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth={2.2} viewBox="0 0 24 24" aria-hidden="true">
        <path strokeLinecap="round" strokeLinejoin="round" d="M16 11V7a4 4 0 0 0-8 0v4M5 9h14l1 12H4L5 9z" />
      </svg>
      {count > 0 && <span className="absolute right-0 top-0 flex h-5 min-w-5 items-center justify-center rounded-full bg-r50 px-1 text-xs font-bold text-white">{count}</span>}
    </Link>
  );
}

export default function Header() {
  const [open, setOpen] = useState(false);
  const { totalItems } = useBasket();
  const path = usePathname();

  return (
    <>
      {path !== "/quiz" && (
        <div className="on-ink bg-ink text-white">
          <p className="wrap py-2.5 text-center text-[0.95rem] leading-snug">
            Where does your money go?{" "}
            <Link href="/quiz" className="link">Take the quiz</Link>
          </p>
        </div>
      )}
      <header className="sticky top-0 z-40 border-b-[2.5px] border-ink bg-white">
        <div className="wrap flex items-center justify-between py-2.5">
          <Link href="/" aria-label="Rands and Sense home"><Logo /></Link>
          <nav className="hidden items-center gap-7 lg:flex" aria-label="Main">
            {nav.map((n) => (
              <Link key={n.href} href={n.href} aria-current={path === n.href ? "page" : undefined} className="font-semibold decoration-r200 decoration-[3px] underline-offset-8 hover:underline aria-[current=page]:underline">{n.label}</Link>
            ))}
            <Basket count={totalItems} />
            <Link href="/free" className="btn btn-orange !min-h-11 !py-2">Get the free planner</Link>
          </nav>
          <div className="flex items-center gap-1 lg:hidden">
            <Basket count={totalItems} />
            <button onClick={() => setOpen(!open)} className="flex h-11 items-center px-2 font-bold" aria-expanded={open} aria-controls="menu">{open ? "Close" : "Menu"}</button>
          </div>
        </div>
        {open && (
          <nav id="menu" className="wrap border-t-2 border-ink/10 pb-5 pt-1 lg:hidden" aria-label="Main">
            {nav.map((n) => (
              <Link key={n.href} href={n.href} onClick={() => setOpen(false)} className="block border-b border-ink/10 py-3.5 text-lg font-semibold">{n.label}</Link>
            ))}
            <Link href="/free" onClick={() => setOpen(false)} className="btn btn-orange mt-5 w-full">Get the free planner</Link>
          </nav>
        )}
      </header>
    </>
  );
}
