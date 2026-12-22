"use client";

import Link from "next/link";
import { useBasket } from "@/context/BasketContext";

export default function AddToBasketButton({ slug }: { slug: string }) {
  const { addItem, items } = useBasket();
  if (items.some((i) => i.slug === slug)) return <Link href="/basket" className="btn btn-line w-full">In your basket. Go to basket</Link>;
  return <button type="button" onClick={() => addItem(slug)} className="btn btn-line w-full">Add to basket</button>;
}
