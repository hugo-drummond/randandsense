import { NextRequest, NextResponse } from "next/server";
import { getProduct, products } from "@/data/products";

export async function POST(req: NextRequest) {
  const secretKey = process.env.YOCO_SECRET_KEY;
  if (!secretKey) {
    return NextResponse.json({ error: "Yoco not configured" }, { status: 500 });
  }

  const formData = await req.formData();
  const origin = req.headers.get("origin") || "http://localhost:3003";

  // Get customer email, marketing opt-in, and product slugs
  const email = formData.get("email") as string | null;
  const marketing = formData.get("marketing") === "yes";
  const slug = formData.get("slug") as string | null;
  const slugs = formData.get("slugs") as string | null;

  let items: { slug: string; name: string; price: number }[] = [];

  if (slugs) {
    // Basket checkout — multiple products
    for (const s of slugs.split(",")) {
      const p = getProduct(s.trim());
      if (p) items.push({ slug: p.slug, name: p.name, price: p.price });
    }
  } else if (slug) {
    // Single product Buy Now
    const p = getProduct(slug);
    if (p) items.push({ slug: p.slug, name: p.name, price: p.price });
  }

  if (items.length === 0) {
    return NextResponse.json({ error: "No valid products" }, { status: 400 });
  }

  const totalAmount = items.reduce((sum, i) => sum + i.price, 0);
  const description = items.length === 1
    ? items[0].name
    : `${items.length} items: ${items.map((i) => i.name).join(", ")}`;

  // Yoco Checkout API — create checkout session
  const resp = await fetch("https://payments.yoco.com/api/checkouts", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${secretKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      amount: totalAmount, // in cents
      currency: "ZAR",
      successUrl: `${origin}/success?slugs=${items.map((i) => i.slug).join(",")}&email=${encodeURIComponent(email || "")}`,
      cancelUrl: `${origin}/basket`,
      failureUrl: `${origin}/basket?error=payment_failed`,
      metadata: {
        product_slugs: items.map((i) => i.slug).join(","),
        product_names: description,
        customer_email: email || "",
        marketing_optin: marketing ? "yes" : "no",
      },
      lineItems: items.map((i) => ({
        displayName: i.name,
        quantity: 1,
        pricingDetails: {
          price: i.price,
        },
      })),
    }),
  });

  const data = await resp.json();

  if (!resp.ok || !data.redirectUrl) {
    console.error("Yoco checkout error:", data);
    return NextResponse.json({ error: "Payment initialization failed", details: data }, { status: 500 });
  }

  return NextResponse.redirect(data.redirectUrl, 303);
}
