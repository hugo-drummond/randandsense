"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { useBasket } from "@/context/BasketContext";

const nav = [
  { label: "Products", href: "/products" },
  { label: "Free Planner", href: "/free" },
  { label: "Quiz", href: "/quiz" },
  { label: "About", href: "/about" },
  { label: "FAQ", href: "/faq" },
];

export default function Header() {
  const [open, setOpen] = useState(false);
  const { totalItems } = useBasket();

  return (
    <header className="sticky top-0 z-50 bg-[var(--primary)] text-white">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        <Link href="/" className="flex items-center gap-2">
          <Image src="/images/logo-sm.png" alt="Rand and Sense" width={140} height={76} className="rounded bg-white/90 px-2 py-1" />
        </Link>
        <nav className="hidden items-center gap-6 md:flex">
          {nav.map((n) => (
            <Link key={n.href} href={n.href} className="text-sm text-gray-300 hover:text-white transition-colors">{n.label}</Link>
          ))}
          <Link href="/basket" className="relative p-2 text-gray-300 hover:text-white transition-colors">
            <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
            </svg>
            {totalItems > 0 && (
              <span className="absolute -right-1 -top-1 flex h-5 w-5 items-center justify-center rounded-full bg-[var(--accent)] text-[10px] font-bold text-white">
                {totalItems}
              </span>
            )}
          </Link>
          <Link href="/free" className="rounded-lg bg-[var(--accent)] px-4 py-2 text-sm font-semibold text-white hover:opacity-90 transition-opacity">Free Planner</Link>
        </nav>
        <div className="flex items-center gap-2 md:hidden">
          <Link href="/basket" className="relative p-2 text-gray-300 hover:text-white">
            <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
            </svg>
            {totalItems > 0 && (
              <span className="absolute -right-1 -top-1 flex h-5 w-5 items-center justify-center rounded-full bg-[var(--accent)] text-[10px] font-bold text-white">
                {totalItems}
              </span>
            )}
          </Link>
          <button onClick={() => setOpen(!open)} className="p-2" aria-label="Menu">
            <svg className="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              {open ? <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /> : <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />}
            </svg>
          </button>
        </div>
      </div>
      {open && (
        <nav className="border-t border-white/10 px-4 pb-4 md:hidden">
          {nav.map((n) => (<Link key={n.href} href={n.href} onClick={() => setOpen(false)} className="block py-3 text-gray-300 hover:text-white">{n.label}</Link>))}
          <Link href="/free" onClick={() => setOpen(false)} className="mt-2 block rounded-lg bg-[var(--accent)] px-4 py-3 text-center font-semibold text-white">Free Planner</Link>
        </nav>
      )}
    </header>
  );
}
