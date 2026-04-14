import Image from "next/image";
import Link from "next/link";
import type { Product } from "@/data/products";

export default function ProductCard({ product, index = 0, priority = false }: { product: Product; index?: number; priority?: boolean }) {
  return (
    <Link href={`/products/${product.slug}`} className="group flex flex-col rounded-2xl border border-[var(--card-border)] bg-[var(--card)] p-6 shadow-sm transition-shadow hover:shadow-lg">
      <div className="relative mb-4 h-48 overflow-hidden rounded-xl bg-[#f5f5f0]">
        <Image
          src={product.image}
          alt={product.name}
          fill
          className="object-contain"
          sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 25vw"
          priority={priority}
        />
      </div>
      {product.type === "bundle" && (
        <span className="mb-2 w-fit rounded-full bg-[var(--accent)]/10 px-3 py-1 text-xs font-semibold text-[var(--accent)]">Bundle — Save more</span>
      )}
      <h3 className="text-lg font-bold text-[var(--primary)] group-hover:text-[var(--accent)] transition-colors">{product.name}</h3>
      <p className="mt-2 flex-1 text-sm text-[var(--text-light)]">{product.shortDescription}</p>
      <div className="mt-4 flex items-center justify-between">
        <span className="text-2xl font-bold text-[var(--primary)]">{product.displayPrice}</span>
        {product.comingSoon ? (
          <span className="rounded-lg bg-gray-200 px-4 py-2 text-sm font-semibold text-gray-500">Coming Soon</span>
        ) : (
          <span className="rounded-lg bg-[var(--accent)] px-4 py-2 text-sm font-semibold text-white group-hover:opacity-90">View</span>
        )}
      </div>
    </Link>
  );
}
