import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { products, getProduct } from "@/data/products";
import ProductCard from "@/components/ProductCard";

export function generateStaticParams() {
  return products.map((p) => ({ slug: p.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const product = getProduct(slug);
  if (!product) return {};
  return {
    title: `${product.name} — Rand and Sense`,
    description: product.shortDescription,
  };
}

const platforms = [
  { name: "GoodNotes", icon: "📱" },
  { name: "OneNote", icon: "💻" },
  { name: "Notability", icon: "✏️" },
  { name: "PDF Expert", icon: "📄" },
  { name: "Print at Home", icon: "🖨️" },
];

const reviews = [
  { name: "Thandi M.", rating: 5, date: "March 2026", text: "Finally a budget planner in Rands! I've been looking for something like this. Easy to use and the daily tracking pages are so simple.", verified: true },
  { name: "James K.", rating: 5, date: "March 2026", text: "Downloaded it, opened in GoodNotes, and started tracking immediately. Love that it works on my iPad.", verified: true },
  { name: "Priya N.", rating: 5, date: "February 2026", text: "I printed this out and stuck it on my fridge. Already saved R800 in the first two weeks just by seeing where my money goes.", verified: true },
  { name: "Sipho D.", rating: 4, date: "February 2026", text: "Great product. Would love to see a version with more savings goal tracking. But for the price, can't complain.", verified: true },
];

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

  const otherProducts = products.filter((p) => p.slug !== product.slug);
  const avgRating = 4.8;
  const reviewCount = reviews.length;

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

      {/* Main product section — Etsy layout */}
      <div className="px-4 py-8">
        <div className="mx-auto max-w-7xl">
          <div className="grid gap-8 lg:grid-cols-[1fr,420px]">

            {/* LEFT — Images */}
            <div>
              {/* Main image */}
              <div className="relative rounded-2xl bg-[var(--bg)] aspect-[4/3] overflow-hidden">
                <Image
                  src={product.image}
                  alt={product.name}
                  fill
                  className="object-contain"
                  sizes="(max-width: 1024px) 100vw, 60vw"
                  priority
                />
              </div>

              {/* Thumbnail strip */}
              <div className="mt-4 grid grid-cols-4 gap-3">
                {product.whatsInside.slice(0, 4).map((_, i) => (
                  <div key={i} className="flex items-center justify-center rounded-lg bg-gradient-to-br from-[var(--primary)]/80 to-[var(--secondary)]/80 p-4 aspect-square">
                    <span className="text-2xl text-white/60">{i + 1}</span>
                  </div>
                ))}
              </div>

              {/* Reviews section — below images like Etsy */}
              <div className="mt-10">
                <h2 className="text-xl font-bold text-[var(--primary)]">Reviews</h2>

                {/* Rating summary */}
                <div className="mt-4 flex items-center gap-6 rounded-xl border border-[var(--card-border)] bg-white p-6">
                  <div className="text-center">
                    <div className="text-4xl font-bold text-[var(--primary)]">{avgRating}</div>
                    <Stars count={5} />
                    <p className="mt-1 text-xs text-[var(--text-light)]">({reviewCount} reviews)</p>
                  </div>
                  <div className="flex-1 space-y-1">
                    {[
                      { label: "Ease of use", score: 5.0 },
                      { label: "Quality", score: 4.8 },
                      { label: "Value", score: 4.9 },
                    ].map((item) => (
                      <div key={item.label} className="flex items-center gap-3 text-sm">
                        <span className="w-24 text-[var(--text-light)]">{item.label}</span>
                        <div className="h-2 flex-1 overflow-hidden rounded-full bg-gray-100">
                          <div className="h-full rounded-full bg-yellow-400" style={{ width: `${(item.score / 5) * 100}%` }} />
                        </div>
                        <span className="w-8 text-right font-medium text-[var(--primary)]">{item.score}</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Individual reviews */}
                <div className="mt-6 space-y-4">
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
              </div>
            </div>

            {/* RIGHT — Sticky details sidebar */}
            <div className="lg:sticky lg:top-20 lg:self-start">
              <div className="rounded-2xl border border-[var(--card-border)] bg-white p-6">
                {/* Badge */}
                {product.type === "bundle" && (
                  <span className="mb-3 inline-block rounded-full bg-[var(--accent)]/10 px-3 py-1 text-xs font-semibold text-[var(--accent)]">
                    Bundle — Best Value
                  </span>
                )}

                {/* Title & price */}
                <h1 className="text-2xl font-bold text-[var(--primary)]">{product.name}</h1>
                <div className="mt-2 flex items-center gap-3">
                  <span className="text-3xl font-bold text-[var(--accent)]">{product.displayPrice}</span>
                  <div className="flex items-center gap-1">
                    <Stars count={5} />
                    <span className="text-sm text-[var(--text-light)]">({reviewCount})</span>
                  </div>
                </div>

                {/* Highlights */}
                <div className="mt-5 space-y-3 border-t border-[var(--card-border)] pt-5">
                  <h3 className="text-sm font-bold text-[var(--primary)]">Highlights</h3>
                  <div className="space-y-2 text-sm text-[var(--text-light)]">
                    <div className="flex items-center gap-2">
                      <span>⬇️</span> Digital download
                    </div>
                    <div className="flex items-center gap-2">
                      <span>📄</span> Digital file type: PDF
                    </div>
                    {product.pages && (
                      <div className="flex items-center gap-2">
                        <span>📝</span> {product.pages} pages
                      </div>
                    )}
                    {product.includes && (
                      <div className="flex items-center gap-2">
                        <span>📦</span> {product.includes}
                      </div>
                    )}
                  </div>
                </div>

                {/* Buy button */}
                <form action="/api/checkout" method="POST" className="mt-5">
                  <input type="hidden" name="slug" value={product.slug} />
                  <button
                    type="submit"
                    className="w-full rounded-xl bg-[var(--accent)] px-6 py-4 text-lg font-bold text-white shadow-lg transition-opacity hover:opacity-90"
                  >
                    Buy Now — {product.displayPrice}
                  </button>
                </form>
                <p className="mt-2 text-center text-xs text-[var(--text-light)]">
                  Instant download · Secure payment via Paystack
                </p>

                {/* Description */}
                <div className="mt-5 border-t border-[var(--card-border)] pt-5">
                  <h3 className="text-sm font-bold text-[var(--primary)]">Description</h3>
                  <p className="mt-2 text-sm leading-relaxed text-[var(--text-light)]">{product.description}</p>
                </div>

                {/* What's inside */}
                <div className="mt-5 border-t border-[var(--card-border)] pt-5">
                  <h3 className="text-sm font-bold text-[var(--primary)]">What&apos;s Inside</h3>
                  <ul className="mt-2 space-y-2">
                    {product.whatsInside.map((item) => (
                      <li key={item} className="flex items-start gap-2 text-sm text-[var(--text-light)]">
                        <span className="mt-0.5 text-[var(--success)]">✓</span>
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Works with */}
                <div className="mt-5 border-t border-[var(--card-border)] pt-5">
                  <h3 className="text-sm font-bold text-[var(--primary)]">Works With</h3>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {platforms.map((p) => (
                      <span key={p.name} className="flex items-center gap-1 rounded-full border border-[var(--card-border)] px-3 py-1 text-xs text-[var(--text-light)]">
                        <span>{p.icon}</span> {p.name}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Delivery */}
                <div className="mt-5 border-t border-[var(--card-border)] pt-5">
                  <h3 className="text-sm font-bold text-[var(--primary)]">Delivery</h3>
                  <p className="mt-1 text-sm font-medium text-[var(--primary)]">Instant Download</p>
                  <p className="mt-1 text-xs text-[var(--text-light)]">
                    Your file will be available to download once payment is confirmed.
                  </p>
                </div>

                {/* Refund policy */}
                <div className="mt-5 border-t border-[var(--card-border)] pt-5">
                  <p className="text-xs text-[var(--text-light)]">
                    Refunds available within 7 days if you haven&apos;t downloaded the file. Contact us on WhatsApp for any issues.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* You may also like */}
      <div className="border-t border-[var(--card-border)] bg-white px-4 py-12">
        <div className="mx-auto max-w-7xl">
          <h2 className="text-2xl font-bold text-[var(--primary)]">You May Also Like</h2>
          <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {otherProducts.map((p) => (
              <ProductCard key={p.slug} product={p} />
            ))}
          </div>
        </div>
      </div>

      {/* Schema */}
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{
          __html: JSON.stringify({
            "@context": "https://schema.org",
            "@type": "Product",
            name: product.name,
            description: product.shortDescription,
            offers: {
              "@type": "Offer",
              price: (product.price / 100).toFixed(2),
              priceCurrency: "ZAR",
              availability: "https://schema.org/InStock",
            },
            aggregateRating: {
              "@type": "AggregateRating",
              ratingValue: avgRating,
              reviewCount: reviewCount,
            },
          }),
        }}
      />
    </>
  );
}
