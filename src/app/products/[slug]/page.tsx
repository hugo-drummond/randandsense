import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import AddToBasketButton from "@/components/AddToBasketButton";
import CheckoutModal from "@/components/CheckoutModal";
import PlannerCover from "@/components/PlannerCover";
import ProductCard from "@/components/ProductCard";
import { bundleSaving, getProduct, products } from "@/data/products";
import { EMAIL } from "@/lib";

export function generateStaticParams() {
  return products.map((p) => ({ slug: p.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const product = getProduct(slug);
  if (!product) return {};
  return {
    title: `${product.name} | Rands and Sense`,
    description: product.shortDescription,
    alternates: { canonical: `/products/${slug}` },
    openGraph: { title: product.name, description: product.shortDescription, type: "website", images: [{ url: product.image }] },
  };
}

export default async function ProductPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const product = getProduct(slug);
  if (!product) notFound();

  const saving = bundleSaving(product);
  const inBundle = product.type === "single" ? products.find((p) => p.bundleOf?.includes(slug)) : undefined;
  const contents = product.bundleOf?.map(getProduct).filter((p) => p !== undefined);
  const related = products.filter((p) => p.slug !== slug && !product.bundleOf?.includes(p.slug) && p.slug !== inBundle?.slug).slice(0, 4);

  const schema = {
    "@context": "https://schema.org",
    "@type": "Product",
    name: product.name,
    description: product.description,
    image: `https://randandcents.co.za${product.image}`,
    brand: { "@type": "Brand", name: "Rands and Sense" },
    offers: {
      "@type": "Offer",
      price: (product.price / 100).toFixed(2),
      priceCurrency: "ZAR",
      availability: product.comingSoon ? "https://schema.org/PreOrder" : "https://schema.org/InStock",
      url: `https://randandcents.co.za/products/${slug}`,
    },
  };

  const crumbs = {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: [
      { "@type": "ListItem", position: 1, name: "Home", item: "https://randandcents.co.za" },
      { "@type": "ListItem", position: 2, name: "Planners", item: "https://randandcents.co.za/products" },
      { "@type": "ListItem", position: 3, name: product.name, item: `https://randandcents.co.za/products/${slug}` },
    ],
  };

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify([schema, crumbs]) }} />
      <div className="wrap pt-6"><Link href="/products" className="link">All planners</Link></div>
      <div className="wrap grid items-start gap-10 pb-16 pt-8 md:grid-cols-[minmax(0,1fr)_1.25fr] lg:gap-20 lg:pb-24">
        <PlannerCover slug={slug} className="mx-auto w-full max-w-[17rem] md:sticky md:top-28 md:max-w-[25rem]" />
        <div>
          <h1 className="!text-[clamp(2.2rem,1.5rem+2.6vw,3.6rem)]">{product.name}</h1>
          <p className="mt-4 max-w-[56ch] text-lg text-ink-soft">{product.description}</p>
          <p className="mt-6 font-display text-4xl leading-none">{product.displayPrice}</p>
          {saving > 0 && <p className="mt-2 font-bold text-r10">R{saving} less than buying them one by one</p>}

          {product.comingSoon ? (
            <div className="mt-6 max-w-[34rem] rounded-xl bg-sky p-5">
              <p className="font-bold">Not on sale yet</p>
              <p className="mt-1">Start with the free 7-day planner and tick the box to hear when this one is ready.</p>
              <Link href="/free" className="btn btn-orange mt-4">Get the free 7-day planner</Link>
            </div>
          ) : (
            <div className="mt-6 max-w-[26rem]">
              <CheckoutModal slug={slug} displayPrice={product.displayPrice} />
              <div className="mt-3"><AddToBasketButton slug={slug} /></div>
              <p className="mt-3 text-[0.95rem] text-ink-soft">Pay by card through Yoco. The PDF comes by email.</p>
            </div>
          )}

          <h2 className="mt-12 !text-2xl">What&apos;s inside</h2>
          <ul className="mt-4 max-w-[34rem]">
            {product.whatsInside.map((item) => <li key={item} className="border-b-2 border-ink/10 py-2.5 last:border-0">{item}</li>)}
          </ul>
          {contents && contents.length > 0 && (
            <p className="mt-4 text-ink-soft">See each one:{" "}
              {contents.map((p, i) => <span key={p.slug}>{i > 0 && ", "}<Link href={`/products/${p.slug}`} className="link">{p.name}</Link></span>)}
            </p>
          )}

          <dl className="mt-10 grid max-w-[34rem] gap-x-8 gap-y-4 sm:grid-cols-[8rem_1fr]">
            <dt className="font-bold">Format</dt><dd>PDF{product.pages ? `, ${product.pages} pages` : ""}, sized for A4</dd>
            <dt className="font-bold">Works in</dt><dd>GoodNotes, Notability, OneNote and PDF Expert, or on paper</dd>
            <dt className="font-bold">Refunds</dt><dd>Within 7 days if you haven&apos;t downloaded the file. Email <a href={`mailto:${EMAIL}`} className="link break-all">{EMAIL}</a>.</dd>
          </dl>
          {inBundle && <p className="mt-8 max-w-[34rem]">This planner is also in the <Link href={`/products/${inBundle.slug}`} className="link">{inBundle.name}</Link>, which costs {inBundle.displayPrice}.</p>}
        </div>
      </div>

      {product.images.length > 0 && (
        <section className="bg-sky">
          <div className="wrap py-14 lg:py-20">
            <h2 className="!text-3xl">Pages from the planner</h2>
            <div className="mt-8 grid max-w-[56rem] gap-6 sm:grid-cols-2">
              {product.images.map((src, i) => <Image key={src} src={src} alt={`Sample page ${i + 1} from the ${product.name}`} width={800} height={1035} sizes="(max-width: 640px) 90vw, 430px" className="h-auto w-full rounded-md border-[2.5px] border-ink bg-white" />)}
            </div>
          </div>
        </section>
      )}

      <section className="wrap py-14 lg:py-20">
        <h2 className="!text-3xl">Other planners</h2>
        <div className="mt-8 grid grid-cols-2 gap-x-5 gap-y-10 lg:grid-cols-4 lg:gap-x-8">
          {related.map((p) => <ProductCard key={p.slug} product={p} />)}
        </div>
      </section>
    </>
  );
}
