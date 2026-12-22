import type { Metadata } from "next";
import Link from "next/link";
import ProductCard from "@/components/ProductCard";
import { products } from "@/data/products";

export const metadata: Metadata = {
  title: "Budget planners in rand, from R15 | Rands and Sense",
  description: "Eight budget planners and four bundles for South Africans, from R15. PDFs to print or use on your tablet.",
  alternates: { canonical: "/products" },
};

export default function ProductsPage() {
  const singles = products.filter((p) => p.type === "single");
  const bundles = products.filter((p) => p.type === "bundle");
  const allSoon = products.every((p) => p.comingSoon);

  const itemListSchema = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: "Budget planners for South Africans",
    description: "PDF budget planners and trackers priced in South African rand.",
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
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(itemListSchema) }} />
      <div className="wrap py-14 lg:py-20">
        <h1>Planners</h1>
        <p className="mt-5 max-w-[54ch] text-xl leading-snug">Pick the one that matches your problem. Each is a PDF you can print or fill in on a tablet, and you pay once.</p>
        {allSoon && (
          <p className="mt-6 max-w-[62ch] border-l-[6px] border-r200 pl-4">
            We&apos;re finishing these now and they aren&apos;t on sale yet. <Link href="/free" className="link">Get the free 7-day planner</Link> and tick the box to hear when they are.
          </p>
        )}
        <h2 className="mt-16 !text-3xl">Single planners</h2>
        <div className="mt-7 grid grid-cols-2 gap-x-5 gap-y-11 lg:grid-cols-4 lg:gap-x-8">
          {singles.map((p) => <ProductCard key={p.slug} product={p} />)}
        </div>
        <h2 className="mt-20 !text-3xl">Bundles</h2>
        <div className="mt-7 grid grid-cols-2 gap-x-5 gap-y-11 lg:grid-cols-4 lg:gap-x-8">
          {bundles.map((p) => <ProductCard key={p.slug} product={p} />)}
        </div>
      </div>
      <section className="bg-sky">
        <div className="wrap flex flex-wrap items-center justify-between gap-6 py-12">
          <h2 className="!text-3xl">Not sure which one?</h2>
          <Link href="/quiz" className="btn btn-ink">Take the 4-question quiz</Link>
        </div>
      </section>
    </>
  );
}
