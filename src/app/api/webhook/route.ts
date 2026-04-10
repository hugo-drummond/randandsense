import { NextRequest, NextResponse } from "next/server";
import crypto from "crypto";

export async function POST(req: NextRequest) {
  const secret = process.env.PAYSTACK_SECRET_KEY;
  if (!secret) return NextResponse.json({ error: "Not configured" }, { status: 500 });
  const body = await req.text();
  const hash = crypto.createHmac("sha512", secret).update(body).digest("hex");
  const signature = req.headers.get("x-paystack-signature");
  if (hash !== signature) return NextResponse.json({ error: "Invalid signature" }, { status: 401 });
  const event = JSON.parse(body);
  if (event.event === "charge.success") {
    const { metadata, customer, amount } = event.data;
    console.log(`Payment received: ${metadata?.product_name} — R${amount / 100} from ${customer?.email}`);
  }
  return NextResponse.json({ received: true });
}
