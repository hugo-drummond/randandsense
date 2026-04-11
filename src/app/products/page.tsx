import type { Metadata } from "next";
import ProductCard from "@/components/ProductCard";
import { products } from "@/data/products";

export const metadata: Metadata = {
  title: "All Planners — Rand and Sense",
  description: "Browse our range of digital budget planners and trackers. Individual planners from R49 or save with a bundle.",
};

export default function ProductsPage() {
  const singles = products.filter((p) => p.type === "single");
  const bundles = products.filter((p) => p.type === "bundle");

  return (
    <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 sm:py-24">
      <h1 className="text-center text-4xl font-extrabold text-[var(--primary)]">All Planners</h1>
      <p className="mx-auto mt-4 max-w-xl text-center text-[var(--text-light)]">
        Budget planners and trackers built for South Africans. All prices in Rands. Download instantly.
      </p>

      {/* Singles */}
      <div className="mt-16">
        <h2 className="text-2xl font-bold text-[var(--primary)]">Individual Planners</h2>
        <div className="mt-8 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {singles.map((p, i) => (
            <ProductCard key={p.slug} product={p} index={i} />
          ))}
        </div>
      </div>

      {/* Bundles */}
      <div className="mt-20">
        <h2 className="text-2xl font-bold text-[var(--primary)]">Bundles — Save More</h2>
        <p className="mt-2 text-[var(--text-light)]">Get everything you need in one package and save.</p>
        <div className="mt-8 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {bundles.map((p, i) => (
            <ProductCard key={p.slug} product={p} index={i} />
          ))}
        </div>
      </div>
    </div>
  );
}
