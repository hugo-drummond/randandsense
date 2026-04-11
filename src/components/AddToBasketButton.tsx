"use client";

import { useBasket } from "@/context/BasketContext";
import { useState } from "react";

export default function AddToBasketButton({ slug, className }: { slug: string; className?: string }) {
  const { addItem, items } = useBasket();
  const [added, setAdded] = useState(false);
  const inBasket = items.some((i) => i.slug === slug);

  function handleClick() {
    if (inBasket) return;
    addItem(slug);
    setAdded(true);
    setTimeout(() => setAdded(false), 2000);
  }

  return (
    <button
      onClick={handleClick}
      className={className || "w-full rounded-xl border-2 border-[var(--primary)] bg-white px-6 py-3 text-base font-bold text-[var(--primary)] transition-colors hover:bg-[var(--primary)] hover:text-white"}
    >
      {inBasket ? "In Basket" : added ? "Added!" : "Add to Basket"}
    </button>
  );
}
