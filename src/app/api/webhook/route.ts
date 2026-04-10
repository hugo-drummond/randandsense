import { NextRequest, NextResponse } from "next/server";
import crypto from "crypto";
import { generateDownloadToken } from "../download/route";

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
    const email = customer?.email || "unknown";
    const slug = metadata?.product_slug;

    console.log(`Payment received: ${metadata?.product_name} — R${amount / 100} from ${email}`);

    // Generate signed download token (expires in 48h)
    if (slug) {
      const token = generateDownloadToken(slug, email);
      const downloadUrl = `${process.env.NEXT_PUBLIC_BASE_URL || "https://randandsense.vercel.app"}/api/download?token=${token}`;
      console.log(`Download link: ${downloadUrl}`);

      // TODO: Send download email via Resend with this link
    }
  }

  return NextResponse.json({ received: true });
}
