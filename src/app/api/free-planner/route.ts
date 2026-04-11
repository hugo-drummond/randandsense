import { NextRequest, NextResponse } from "next/server";
import { Resend } from "resend";

const resend = new Resend(process.env.RESEND_API_KEY);

export async function POST(req: NextRequest) {
  const { email } = await req.json();

  if (!email) {
    return NextResponse.json({ error: "Email required" }, { status: 400 });
  }

  const baseUrl = process.env.NEXT_PUBLIC_BASE_URL || "https://randandcents.co.za";

  const html = `
    <div style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:500px;margin:0 auto;padding:20px;">
      <div style="text-align:center;margin-bottom:24px;">
        <h1 style="color:#0d4f4f;font-size:24px;margin:0;">Rands and Cents</h1>
        <p style="color:#6b7280;font-size:14px;">Your free planner is here!</p>
      </div>

      <div style="background:#f0f7f5;border-radius:12px;padding:24px;">
        <p style="color:#2C2C2C;font-size:15px;margin:0 0 16px;">Hi there,</p>
        <p style="color:#2C2C2C;font-size:15px;margin:0 0 20px;">Thanks for trying Rands and Cents! Here's your free 7-day budget planner:</p>

        <div style="text-align:center;padding:16px 0;">
          <a href="${baseUrl}/downloads/free-7-day-planner.pdf" style="display:inline-block;padding:12px 32px;background:#e94560;color:white;border-radius:8px;text-decoration:none;font-weight:600;font-size:16px;">Download Free Planner</a>
        </div>
      </div>

      <div style="margin-top:24px;padding:16px;background:#fff;border:1px solid #e5e7eb;border-radius:12px;">
        <h3 style="color:#0d4f4f;font-size:14px;margin:0 0 8px;">How to use it:</h3>
        <ol style="color:#6b7280;font-size:13px;padding-left:20px;margin:0;">
          <li style="margin-bottom:4px;">Download the PDF</li>
          <li style="margin-bottom:4px;">Open in GoodNotes, Notability, OneNote, or print it</li>
          <li style="margin-bottom:4px;">Track every rand for 7 days</li>
          <li>See where your money actually goes</li>
        </ol>
      </div>

      <div style="text-align:center;margin-top:24px;">
        <p style="color:#0d4f4f;font-size:14px;font-weight:600;">Ready for the full 30 days?</p>
        <a href="${baseUrl}/products" style="color:#e94560;font-size:14px;">Browse our full planners →</a>
      </div>

      <div style="text-align:center;margin-top:24px;">
        <p style="color:#6b7280;font-size:12px;">Questions? WhatsApp us at 061 529 5698</p>
        <p style="color:#6b7280;font-size:12px;">randandcents.co.za</p>
      </div>
    </div>
  `;

  try {
    const { data, error } = await resend.emails.send({
      from: "Rands and Cents <hello@randandcents.co.za>",
      to: email,
      subject: "Your free 7-day budget planner is ready!",
      html,
    });

    if (error) {
      console.error("Resend error:", error);
      return NextResponse.json({ error: "Failed to send" }, { status: 500 });
    }

    return NextResponse.json({ success: true, id: data?.id });
  } catch (err) {
    console.error("Email error:", err);
    return NextResponse.json({ error: "Failed to send" }, { status: 500 });
  }
}
