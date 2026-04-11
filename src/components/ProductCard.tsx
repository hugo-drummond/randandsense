import Image from "next/image";
import Link from "next/link";
import type { Product } from "@/data/products";

const cardColors = [
  "bg-gradient-to-br from-[#f0faf9] to-[#e0f2f1]",  // teal light
  "bg-gradient-to-br from-[#1a1a2e] to-[#2d1b2e]",  // dark purple
  "bg-gradient-to-br from-[#fef3c7] to-[#fde68a]",  // warm amber
  "bg-gradient-to-br from-[#ede9fe] to-[#ddd6fe]",  // lavender
  "bg-gradient-to-br from-[#d1fae5] to-[#a7f3d0]",  // mint green
  "bg-gradient-to-br from-[#1a1a2e] to-[#16213e]",  // dark navy
  "bg-gradient-to-br from-[#ffe4e6] to-[#fecdd3]",  // rose
  "bg-gradient-to-br from-[#e0f2fe] to-[#bae6fd]",  // sky blue
  "bg-gradient-to-br from-[#f0faf9] to-[#e0f2f1]",  // teal light
  "bg-gradient-to-br from-[#2d1b2e] to-[#1a1a2e]",  // dark purple
  "bg-gradient-to-br from-[#fef3c7] to-[#fde68a]",  // warm amber
  "bg-gradient-to-br from-[#1a1a2e] to-[#16213e]",  // dark navy
];

export default function ProductCard({ product, index = 0 }: { product: Product; index?: number }) {
  const colorClass = cardColors[index % cardColors.length];

  return (
    <Link href={`/products/${product.slug}`} className="group flex flex-col rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-6 shadow-sm transition-shadow hover:shadow-lg">
      <div className={`relative mb-4 h-48 overflow-hidden rounded-xl ${colorClass}`}>
        <Image
          src={product.image}
          alt={product.name}
          fill
          className="object-contain"
          sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 25vw"
        />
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
