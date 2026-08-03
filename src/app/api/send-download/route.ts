import { NextRequest, NextResponse } from "next/server";
import { Resend } from "resend";
import { getProduct } from "@/data/products";
import { generateDownloadToken } from "../download/route";

const resend = new Resend(process.env.RESEND_API_KEY);

export async function POST(req: NextRequest) {
  const { email, slugs } = await req.json();

  if (!email || !slugs) {
    return NextResponse.json({ error: "Missing email or slugs" }, { status: 400 });
  }

  const products = slugs.split(",").map((s: string) => getProduct(s.trim())).filter(Boolean);
  if (products.length === 0) {
    return NextResponse.json({ error: "No valid products" }, { status: 400 });
  }

  const baseUrl = process.env.NEXT_PUBLIC_BASE_URL || "https://randandcents.co.za";

  // Each link carries a signed 48-hour token and goes through /api/download,
  // which fetches the file from private storage. Linking to /downloads/<slug>.pdf
  // would serve the paid PDF statically to anyone who guessed the filename.
  let downloadLinks: string;
  try {
    downloadLinks = products.map((p: any) => {
      const token = generateDownloadToken(p.slug, email);
      return `<tr>
      <td style="padding:12px 0;border-bottom:1px solid #e5e7eb;">
        <strong style="color:#0d4f4f;">${p.name}</strong><br>
        <a href="${baseUrl}/api/download?token=${encodeURIComponent(token)}" style="display:inline-block;margin-top:8px;padding:8px 20px;background:#e94560;color:white;border-radius:8px;text-decoration:none;font-weight:600;">Download PDF</a>
      </td>
    </tr>`;
    }).join("");
  } catch (err) {
    console.error("Cannot issue download tokens:", err);
    return NextResponse.json({ error: "Downloads are not configured" }, { status: 503 });
  }

  const html = `
    <div style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:500px;margin:0 auto;padding:20px;">
      <div style="text-align:center;margin-bottom:24px;">
        <h1 style="color:#0d4f4f;font-size:24px;margin:0;">Rands and Sense</h1>
        <p style="color:#6b7280;font-size:14px;">Your download is ready!</p>
      </div>

      <div style="background:#f0f7f5;border-radius:12px;padding:24px;">
        <p style="color:#2C2C2C;font-size:15px;margin:0 0 16px;">Hi there,</p>
        <p style="color:#2C2C2C;font-size:15px;margin:0 0 20px;">Thank you for your purchase! Your planner${products.length > 1 ? "s are" : " is"} ready to download:</p>

        <table style="width:100%;">${downloadLinks}</table>
      </div>

      <div style="margin-top:24px;padding:16px;background:#fff;border:1px solid #e5e7eb;border-radius:12px;">
        <h3 style="color:#0d4f4f;font-size:14px;margin:0 0 8px;">How to use your planner:</h3>
        <ol style="color:#6b7280;font-size:13px;padding-left:20px;margin:0;">
          <li style="margin-bottom:4px;">Download the PDF</li>
          <li style="margin-bottom:4px;">Open in GoodNotes, Notability, OneNote, or print it</li>
          <li>Start tracking your budget today!</li>
        </ol>
      </div>

      <div style="text-align:center;margin-top:24px;">
        <p style="color:#6b7280;font-size:12px;">Questions? <a href="https://wa.me/27615295698" style="color:#25D366;text-decoration:none;">WhatsApp us</a></p>
        <p style="color:#6b7280;font-size:12px;">randandcents.co.za</p>
      </div>
    </div>
  `;

  try {
    const { data, error } = await resend.emails.send({
      from: "Rands and Sense <hello@randandcents.co.za>",
      to: email,
      subject: `Your ${products.length > 1 ? "planners are" : "planner is"} ready to download!`,
      html,
    });

    if (error) {
      console.error("Resend error:", error);
      return NextResponse.json({ error: "Failed to send email", details: error }, { status: 500 });
    }

    return NextResponse.json({ success: true, id: data?.id });
  } catch (err) {
    console.error("Email send error:", err);
    return NextResponse.json({ error: "Failed to send email" }, { status: 500 });
  }
}
