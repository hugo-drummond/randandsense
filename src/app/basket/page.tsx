"use client";

import Image from "next/image";
import Link from "next/link";
import { useBasket } from "@/context/BasketContext";

export default function BasketPage() {
  const { items, removeItem, clearBasket, totalPrice, getProduct } = useBasket();

  if (items.length === 0) {
    return (
      <div className="px-4 py-20 text-center">
        <div className="mx-auto max-w-md">
          <svg className="mx-auto h-16 w-16 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
          </svg>
          <h1 className="mt-4 text-2xl font-bold text-[var(--primary)]">Your basket is empty</h1>
          <p className="mt-2 text-[var(--text-light)]">Browse our planners and add something you like.</p>
          <Link href="/products" className="mt-6 inline-block rounded-xl bg-[var(--accent)] px-8 py-3 font-bold text-white hover:opacity-90">
            Browse Products
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="px-4 py-8">
      <div className="mx-auto max-w-3xl">
        <h1 className="text-2xl font-bold text-[var(--primary)]">Your Basket</h1>
        <p className="mt-1 text-sm text-[var(--text-light)]">{items.length} item{items.length !== 1 ? "s" : ""}</p>

        <div className="mt-6 space-y-4">
          {items.map((item) => {
            const product = getProduct(item.slug);
            if (!product) return null;
            return (
              <div key={item.slug} className="flex items-center gap-4 rounded-xl border border-[var(--card-border)] bg-white p-4">
                <Link href={`/products/${product.slug}`} className="relative h-20 w-16 shrink-0 overflow-hidden rounded-lg bg-[#f5f5f0]">
                  <Image src={product.image} alt={product.name} fill className="object-contain" sizes="64px" />
                </Link>
                <div className="flex-1">
                  <Link href={`/products/${product.slug}`} className="font-semibold text-[var(--primary)] hover:underline">{product.name}</Link>
                  <p className="text-xs text-[var(--text-light)]">{product.shortDescription}</p>
                </div>
                <div className="text-right">
                  <p className="text-lg font-bold text-[var(--accent)]">{product.displayPrice}</p>
                  <button
                    onClick={() => removeItem(item.slug)}
                    className="mt-1 text-xs text-red-500 hover:underline"
                  >
                    Remove
                  </button>
                </div>
              </div>
            );
          })}
        </div>

        {/* Order summary */}
        <div className="mt-8 rounded-xl border border-[var(--card-border)] bg-white p-6">
          <h2 className="text-lg font-bold text-[var(--primary)]">Order Summary</h2>
          <div className="mt-4 space-y-2">
            {items.map((item) => {
              const product = getProduct(item.slug);
              if (!product) return null;
              return (
                <div key={item.slug} className="flex justify-between text-sm">
                  <span className="text-[var(--text-light)]">{product.name}</span>
                  <span className="font-medium">{product.displayPrice}</span>
                </div>
              );
            })}
          </div>
          <div className="mt-4 flex justify-between border-t border-[var(--card-border)] pt-4">
            <span className="text-lg font-bold text-[var(--primary)]">Total</span>
            <span className="text-lg font-bold text-[var(--accent)]">R{Math.round(totalPrice / 100)}</span>
          </div>

          <form action="/api/checkout" method="POST" className="mt-4 space-y-3">
            <input type="hidden" name="slugs" value={items.map((i) => i.slug).join(",")} />
            <input
              type="email"
              name="email"
              required
              placeholder="Your email (for download links)"
              className="w-full rounded-lg border border-[var(--card-border)] px-4 py-3 text-sm text-[var(--text)] placeholder:text-[var(--text-light)] focus:border-[var(--primary)] focus:outline-none"
            />
            <label className="flex items-start gap-2 text-xs text-[var(--text-light)] cursor-pointer">
              <input type="checkbox" name="marketing" value="yes" className="mt-0.5 rounded" />
              <span>Send me budget tips and money-saving offers</span>
            </label>
            <button
              type="submit"
              className="w-full rounded-xl bg-[var(--accent)] px-6 py-4 text-lg font-bold text-white shadow-lg transition-opacity hover:opacity-90"
            >
              Checkout — R{Math.round(totalPrice / 100)}
            </button>
          </form>
          <p className="mt-2 text-center text-xs text-[var(--text-light)]">
            Instant download · Secure payment
          </p>

          <div className="mt-4 flex items-center justify-between">
            <button onClick={clearBasket} className="text-xs text-red-500 hover:underline">
              Clear basket
            </button>
            <Link href="/products" className="text-xs text-[var(--accent)] hover:underline">
              Continue shopping
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
