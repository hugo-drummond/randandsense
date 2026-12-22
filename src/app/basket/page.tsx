"use client";

import Image from "next/image";
import Link from "next/link";
import CheckoutModal from "@/components/CheckoutModal";
import PlannerCover from "@/components/PlannerCover";
import { useBasket } from "@/context/BasketContext";

export default function BasketPage() {
  const { items, removeItem, clearBasket, totalPrice, getProduct } = useBasket();
  const list = items.map((i) => getProduct(i.slug)).filter((p) => p !== undefined);
  const total = `R${Math.round(totalPrice / 100)}`;

  if (list.length === 0)
    return (
      <section className="flex-1 overflow-hidden bg-r200">
        <div className="wrap grid items-end gap-8 pt-14 md:grid-cols-[1.3fr_1fr] lg:pt-20">
          <div className="pb-6 md:pb-20">
            <h1>Nothing in here yet</h1>
            <p className="mt-5 max-w-[40ch] text-xl leading-snug">That&apos;s one way to stick to a budget.</p>
            <Link href="/products" className="btn btn-ink mt-7">Look at the planners</Link>
          </div>
          <Image src="/images/brand/broke.webp" alt="" width={661} height={1422} loading="eager" sizes="240px" className="mx-auto -mb-20 h-auto w-44 md:w-60" />
        </div>
      </section>
    );

  return (
    <div className="wrap max-w-[56rem] py-14 lg:py-20">
      <h1>Your basket</h1>
      <ul className="mt-10">
        {list.map((p) => (
          <li key={p.slug} className="grid grid-cols-[4.5rem_1fr_auto] items-center gap-5 border-b-2 border-ink/15 py-5">
            <PlannerCover slug={p.slug} />
            <div>
              <Link href={`/products/${p.slug}`} className="text-lg font-bold hover:underline">{p.name}</Link>
              <button onClick={() => removeItem(p.slug)} className="mt-1 block py-1 underline underline-offset-4" aria-label={`Remove ${p.name}`}>Remove</button>
            </div>
            <span className="text-lg font-bold">{p.displayPrice}</span>
          </li>
        ))}
      </ul>
      <div className="mt-8 ml-auto max-w-[24rem]">
        <p className="flex items-baseline justify-between"><span className="text-lg font-bold">Total</span><span className="font-display text-4xl">{total}</span></p>
        <div className="mt-5"><CheckoutModal slugs={list.map((p) => p.slug).join(",")} displayPrice={total} /></div>
        <p className="mt-3 text-[0.95rem] text-ink-soft">Pay by card through Yoco. The PDFs come by email.</p>
        <div className="mt-5 flex justify-between"><Link href="/products" className="link">Keep looking</Link><button onClick={clearBasket} className="underline underline-offset-4">Empty the basket</button></div>
      </div>
    </div>
  );
}
