import { NextRequest, NextResponse } from "next/server";

export async function POST(req: NextRequest) {
  const body = await req.text();
  const event = JSON.parse(body);

  // Yoco sends webhook events for payment status changes
  if (event.type === "payment.succeeded") {
    const { metadata, amount, currency } = event.payload;
    const slugs = metadata?.product_slugs || "unknown";
    const names = metadata?.product_names || "unknown";

    console.log(`[Yoco] Payment succeeded: ${names} — ${currency} ${amount / 100}`);
    console.log(`[Yoco] Product slugs: ${slugs}`);

    // TODO: Send download email with PDF links
  }

  return NextResponse.json({ received: true });
}
