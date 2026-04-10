import Link from "next/link";
import type { Product } from "@/data/products";

export default function ProductCard({ product }: { product: Product }) {
  return (
    <Link href={`/products/${product.slug}`} className="group flex flex-col rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-6 shadow-sm transition-shadow hover:shadow-lg">
      <div className="mb-4 flex h-48 items-center justify-center rounded-xl bg-gradient-to-br from-[var(--primary)] to-[var(--secondary)]">
        <span className="text-4xl">{product.type === "bundle" ? "\u{1F4E6}" : "\u{1F4CB}"}</span>
      </div>
      {product.type === "bundle" && (
        <span className="mb-2 w-fit rounded-full bg-[var(--accent)]/10 px-3 py-1 text-xs font-semibold text-[var(--accent)]">Bundle — Save more</span>
      )}
      <h3 className="text-lg font-bold text-[var(--primary)] group-hover:text-[var(--accent)] transition-colors">{product.name}</h3>
      <p className="mt-2 flex-1 text-sm text-[var(--text-light)]">{product.shortDescription}</p>
      <div className="mt-4 flex items-center justify-between">
        <span className="text-2xl font-bold text-[var(--primary)]">{product.displayPrice}</span>
        <span className="rounded-lg bg-[var(--accent)] px-4 py-2 text-sm font-semibold text-white group-hover:opacity-90">View</span>
      </div>
    </Link>
  );
}
