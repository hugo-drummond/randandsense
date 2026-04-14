import type { Metadata } from "next";
import ProductCard from "@/components/ProductCard";
import { products } from "@/data/products";

export const metadata: Metadata = {
  title: "Digital Budget Planners in Rands — PDF Downloads | Rands and Sense",
  description: "Browse our range of digital budget planners and trackers for South Africans. Individual planners from R15 or save with a bundle. Instant PDF download.",
  alternates: { canonical: "/products" },
};

export default function ProductsPage() {
  const singles = products.filter((p) => p.type === "single");
  const bundles = products.filter((p) => p.type === "bundle");

  const itemListSchema = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: "Budget Planners for South Africans",
    description: "Digital PDF budget planners and trackers priced in South African Rands.",
    url: "https://randandcents.co.za/products",
    itemListElement: products.map((p, i) => ({
      "@type": "ListItem",
      position: i + 1,
      url: `https://randandcents.co.za/products/${p.slug}`,
      name: p.name,
    })),
  };

  return (
    <>
    <script
      type="application/ld+json"
      dangerouslySetInnerHTML={{ __html: JSON.stringify(itemListSchema) }}
    />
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
    </>
  );
}
