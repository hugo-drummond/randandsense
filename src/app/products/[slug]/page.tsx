import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { products, getProduct } from "@/data/products";
import { getReviews } from "@/data/reviews";
import ProductCard from "@/components/ProductCard";
import ImageGallery from "@/components/ImageGallery";
import Accordion from "@/components/Accordion";
import AddToBasketButton from "@/components/AddToBasketButton";
import CheckoutModal from "@/components/CheckoutModal";

export function generateStaticParams() {
  return products.map((p) => ({ slug: p.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const product = getProduct(slug);
  if (!product) return {};
  return {
    title: `${product.name} — Rands and Sense`,
    description: product.shortDescription,
    alternates: { canonical: `/products/${slug}` },
    openGraph: {
      title: product.name,
      description: product.shortDescription,
      type: "website",
      images: [{ url: product.image }],
    },
  };
}

const platforms = ["GoodNotes", "OneNote", "Notability", "PDF Expert", "Print at Home"];

function Stars({ count }: { count: number }) {
  return (
    <div className="flex gap-0.5">
      {[1, 2, 3, 4, 5].map((i) => (
        <svg key={i} className={`h-4 w-4 ${i <= count ? "text-yellow-400" : "text-gray-200"}`} fill="currentColor" viewBox="0 0 20 20">
          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
        </svg>
      ))}
    </div>
  );
}

export default async function ProductPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const product = getProduct(slug);
  if (!product) notFound();

  const reviews = getReviews(slug);
  const avgRating = reviews.reduce((a, r) => a + r.rating, 0) / reviews.length;
  const reviewCount = reviews.length;

  // Related products: same type, max 4, exclude self
  const related = products
    .filter((p) => p.slug !== product.slug)
    .filter((p) => p.type === product.type || p.type === "bundle")
    .slice(0, 4);

  // Bundle savings calculation
  const individualTotal = product.type === "bundle"
    ? products.filter((p) => p.type === "single").reduce((a, p) => a + p.price, 0)
    : 0;
  const savings = individualTotal > 0 ? Math.round((individualTotal - product.price) / 100) : 0;

  return (
    <>
      {/* Breadcrumb */}
      <div className="border-b border-[var(--card-border)] bg-white px-4 py-3">
        <div className="mx-auto max-w-7xl text-sm text-[var(--text-light)]">
          <Link href="/" className="hover:text-[var(--accent)]">Home</Link>
          <span className="mx-2">/</span>
          <Link href="/products" className="hover:text-[var(--accent)]">Products</Link>
          <span className="mx-2">/</span>
          <span className="text-[var(--primary)]">{product.name}</span>
        </div>
      </div>

      {/* Main product section */}
      <div className="px-4 py-8">
        <div className="mx-auto max-w-7xl">
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "24px" }}>

            {/* LEFT — Images */}
            <div>
              <ImageGallery images={product.images} alt={product.name} />
            </div>

            {/* RIGHT — Details sidebar, same height as image */}
            <div style={{ alignSelf: "start" }}>
              <div className="rounded-2xl border border-[var(--card-border)] bg-white p-5">
                {/* Badge */}
                {product.type === "bundle" && savings > 0 && (
                  <span className="mb-3 inline-block rounded-full bg-[var(--success)]/10 px-3 py-1 text-xs font-semibold text-[var(--success)]">
                    Bundle — Save R{savings}
                  </span>
                )}

                {/* Title & price */}
                <h1 className="text-2xl font-bold text-[var(--primary)]">{product.name}</h1>
                <div className="mt-2 flex items-center gap-3">
                  <span className="text-3xl font-bold text-[var(--accent)]">{product.displayPrice}</span>
                  {!product.comingSoon && (
                    <div className="flex items-center gap-1">
                      <Stars count={Math.round(avgRating)} />
                      <span className="text-sm text-[var(--text-light)]">({reviewCount})</span>
                    </div>
                  )}
                </div>

                {/* Money-back guarantee */}
                <div className="mt-2 flex items-center gap-2 rounded-lg bg-green-50 px-3 py-2 text-xs text-green-700">
                  <svg className="h-4 w-4 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" /></svg>
                  7-day money-back guarantee — no questions asked
                </div>

                {/* Highlights */}
                <div className="mt-3 space-y-1.5 border-t border-[var(--card-border)] pt-3">
                  <div className="flex items-center gap-3 text-sm text-[var(--text-light)]">
                    <svg className="h-4 w-4 shrink-0 text-[var(--success)]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" /></svg>
                    Instant digital download
                  </div>
                  <div className="flex items-center gap-3 text-sm text-[var(--text-light)]">
                    <svg className="h-4 w-4 shrink-0 text-[var(--success)]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>
                    PDF format{product.pages ? ` · ${product.pages} pages` : ""}
                  </div>
                  {product.includes && (
                    <div className="flex items-center gap-3 text-sm text-[var(--text-light)]">
                      <svg className="h-4 w-4 shrink-0 text-[var(--success)]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" /></svg>
                      {product.includes}
                    </div>
                  )}
                </div>

                {/* Buy buttons or Coming Soon */}
                {product.comingSoon ? (
                  <div className="mt-3 space-y-3">
                    <div className="w-full rounded-xl bg-gray-200 px-6 py-3 text-center text-base font-bold text-gray-500">
                      Coming Soon
                    </div>
                    <p className="text-center text-sm text-[var(--text-light)]">
                      This planner is being perfected. Get the <Link href="/free" className="font-semibold text-[var(--accent)] hover:underline">free planner</Link> while you wait.
                    </p>
                  </div>
                ) : (
                  <>
                    <div className="mt-3 space-y-2">
                      <CheckoutModal slug={product.slug} displayPrice={product.displayPrice} />
                      <AddToBasketButton slug={product.slug} />
                    </div>
                    <p className="mt-1.5 text-center text-xs text-[var(--text-light)]">
                      Instant download · Secure payment
                    </p>
                  </>
                )}

                {/* Cross-sell for singles */}
                {!product.comingSoon && product.type === "single" && (
                  <div className="mt-2 rounded-lg border border-dashed border-[var(--accent)]/30 bg-[var(--accent)]/5 p-2 text-center">
                    <p className="text-xs text-[var(--text-light)]">
                      Want everything?{" "}
                      <Link href="/products/complete-finance-bundle" className="font-semibold text-[var(--accent)] hover:underline">
                        Get the Complete Bundle for R69
                      </Link>
                      {" "}and save R{Math.round((products.filter(p => p.type === "single").reduce((a, p) => a + p.price, 0) - 6900) / 100)}.
                    </p>
                  </div>
                )}

                {/* Collapsible sections */}
                <Accordion title="Description">
                  <p className="text-sm leading-relaxed text-[var(--text-light)]">{product.description}</p>
                </Accordion>

                <Accordion title="What's Inside">
                  <ul className="space-y-2">
                    {product.whatsInside.map((item) => (
                      <li key={item} className="flex items-start gap-2 text-sm text-[var(--text-light)]">
                        <svg className="mt-0.5 h-4 w-4 shrink-0 text-[var(--success)]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg>
                        {item}
                      </li>
                    ))}
                  </ul>
                </Accordion>

                <Accordion title="Works With">
                  <div className="flex flex-wrap gap-2">
                    {platforms.map((p) => (
                      <span key={p} className="rounded-full border border-[var(--card-border)] px-3 py-1 text-xs text-[var(--text-light)]">
                        {p}
                      </span>
                    ))}
                  </div>
                </Accordion>

                <Accordion title="Delivery & Refunds">
                  <div className="space-y-3 text-sm text-[var(--text-light)]">
                    <div>
                      <p className="font-medium text-[var(--primary)]">Instant Download</p>
                      <p className="mt-1 text-xs">Your file will be available to download once payment is confirmed.</p>
                    </div>
                    <div>
                      <p className="font-medium text-[var(--primary)]">Refund Policy</p>
                      <p className="mt-1 text-xs">Refunds available within 7 days if you haven&apos;t downloaded the file. Contact us on WhatsApp for any issues.</p>
                    </div>
                  </div>
                </Accordion>
              </div>
            </div>
          </div>

          {/* Reviews section — only for launched products */}
          {!product.comingSoon && <div className="mt-12">
            <h2 className="text-xl font-bold text-[var(--primary)]">Reviews</h2>
            <div className="mt-4 flex items-center gap-6 rounded-xl border border-[var(--card-border)] bg-white p-6">
              <div className="text-center">
                <div className="text-4xl font-bold text-[var(--primary)]">{avgRating.toFixed(1)}</div>
                <Stars count={Math.round(avgRating)} />
                <p className="mt-1 text-xs text-[var(--text-light)]">({reviewCount} reviews)</p>
              </div>
              <div className="flex-1 space-y-1">
                {[
                  { label: "Ease of use", score: Math.min(5, avgRating + 0.1) },
                  { label: "Quality", score: avgRating },
                  { label: "Value", score: Math.min(5, avgRating + 0.2) },
                ].map((item) => (
                  <div key={item.label} className="flex items-center gap-3 text-sm">
                    <span className="w-24 text-[var(--text-light)]">{item.label}</span>
                    <div className="h-2 flex-1 overflow-hidden rounded-full bg-gray-100">
                      <div className="h-full rounded-full bg-yellow-400" style={{ width: `${(item.score / 5) * 100}%` }} />
                    </div>
                    <span className="w-8 text-right font-medium text-[var(--primary)]">{item.score.toFixed(1)}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="mt-6 grid gap-4 sm:grid-cols-2">
              {reviews.map((review, i) => (
                <div key={i} className="rounded-xl border border-[var(--card-border)] bg-white p-5">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <Stars count={review.rating} />
                      {review.verified && (
                        <span className="rounded-full bg-green-50 px-2 py-0.5 text-xs font-medium text-green-600">Verified</span>
                      )}
                    </div>
                    <span className="text-xs text-[var(--text-light)]">{review.date}</span>
                  </div>
                  <p className="mt-3 text-sm text-[var(--text)]">{review.text}</p>
                  <p className="mt-2 text-xs font-medium text-[var(--text-light)]">{review.name}</p>
                </div>
              ))}
            </div>
          </div>}
        </div>
      </div>

      {/* Mobile sticky bar */}
      {product.comingSoon ? (
        <div className="fixed bottom-0 left-0 right-0 z-40 border-t border-[var(--card-border)] bg-white p-3 shadow-lg lg:hidden">
          <div className="flex items-center justify-between gap-3">
            <p className="text-sm font-bold text-[var(--primary)]">{product.name}</p>
            <span className="rounded-xl bg-gray-200 px-6 py-2.5 text-sm font-bold text-gray-500">Coming Soon</span>
          </div>
        </div>
      ) : (
        <div className="fixed bottom-0 left-0 right-0 z-40 border-t border-[var(--card-border)] bg-white p-3 shadow-lg lg:hidden">
          <div className="flex items-center gap-2">
            <p className="shrink-0 text-lg font-bold text-[var(--accent)]">{product.displayPrice}</p>
            <AddToBasketButton slug={product.slug} className="flex-1 rounded-xl border-2 border-[var(--primary)] bg-white px-3 py-2.5 text-sm font-bold text-[var(--primary)]" />
            <form action="/api/checkout" method="POST" className="flex-1">
              <input type="hidden" name="slug" value={product.slug} />
              <button type="submit" className="w-full rounded-xl bg-[var(--accent)] px-3 py-2.5 text-sm font-bold text-white shadow-lg">
                Buy Now
              </button>
            </form>
          </div>
        </div>
      )}

      {/* You may also like — max 4 related */}
      <div className="border-t border-[var(--card-border)] bg-white px-4 py-12 pb-24 lg:pb-12">
        <div className="mx-auto max-w-7xl">
          <h2 className="text-2xl font-bold text-[var(--primary)]">You May Also Like</h2>
          <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {related.map((p, i) => (
              <ProductCard key={p.slug} product={p} index={i} />
            ))}
          </div>
        </div>
      </div>

      {/* Schema — Product */}
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "Product",
            name: product.name,
            description: product.shortDescription,
            image: product.images.map((img) => `https://randandcents.co.za${img}`),
            url: `https://randandcents.co.za/products/${product.slug}`,
            brand: { "@type": "Brand", name: "Rands and Sense" },
            offers: {
              "@type": "Offer",
              url: `https://randandcents.co.za/products/${product.slug}`,
              price: (product.price / 100).toFixed(2),
              priceCurrency: "ZAR",
              availability: product.comingSoon
                ? "https://schema.org/PreOrder"
                : "https://schema.org/InStock",
              seller: {
                "@type": "Organization",
                name: "Rands and Sense",
                url: "https://randandcents.co.za",
              },
              itemCondition: "https://schema.org/NewCondition",
            },
            ...(reviewCount > 0 && !product.comingSoon
              ? {
                  aggregateRating: {
                    "@type": "AggregateRating",
                    ratingValue: avgRating.toFixed(1),
                    reviewCount,
                    bestRating: "5",
                    worstRating: "1",
                  },
                }
              : {}),
          }),
        }}
      />
      {/* Schema — BreadcrumbList */}
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            itemListElement: [
              { "@type": "ListItem", position: 1, name: "Home", item: "https://randandcents.co.za" },
              { "@type": "ListItem", position: 2, name: "All Planners", item: "https://randandcents.co.za/products" },
              { "@type": "ListItem", position: 3, name: product.name, item: `https://randandcents.co.za/products/${product.slug}` },
            ],
          }),
        }}
      />
    </>
  );
}
