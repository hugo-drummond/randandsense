import { NextRequest, NextResponse } from "next/server";
import { getProduct } from "@/data/products";

export async function POST(req: NextRequest) {
  const secretKey = process.env.PAYSTACK_SECRET_KEY;
  if (!secretKey) {
    return NextResponse.json({ error: "Paystack not configured" }, { status: 500 });
  }
  const formData = await req.formData();
  const slug = formData.get("slug") as string;
  const product = getProduct(slug);
  if (!product) {
    return NextResponse.json({ error: "Product not found" }, { status: 404 });
  }
  const origin = req.headers.get("origin") || "http://localhost:3000";
  const resp = await fetch("https://api.paystack.co/transaction/initialize", {
    method: "POST",
    headers: { Authorization: `Bearer ${secretKey}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      amount: product.price,
      currency: "ZAR",
      callback_url: `${origin}/success?product=${slug}`,
      metadata: { product_slug: slug, product_name: product.name },
      channels: ["card", "bank_transfer", "eft"],
    }),
  });
  const data = await resp.json();
  if (!data.status || !data.data?.authorization_url) {
    return NextResponse.json({ error: "Payment initialization failed" }, { status: 500 });
  }
  return NextResponse.redirect(data.data.authorization_url, 303);
}
