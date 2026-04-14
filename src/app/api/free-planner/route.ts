import { NextRequest, NextResponse } from "next/server";
import { Resend } from "resend";

const resend = new Resend(process.env.RESEND_API_KEY);

export async function POST(req: NextRequest) {
  const { email, marketing, recaptchaToken } = await req.json();

  if (!email) {
    return NextResponse.json({ error: "Email required" }, { status: 400 });
  }

  // Verify reCAPTCHA
  if (recaptchaToken && process.env.RECAPTCHA_SECRET_KEY) {
    const captchaResp = await fetch("https://www.google.com/recaptcha/api/siteverify", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: `secret=${process.env.RECAPTCHA_SECRET_KEY}&response=${recaptchaToken}`,
    });
    const captchaData = await captchaResp.json();
    if (!captchaData.success || captchaData.score < 0.3) {
      console.log(`[reCAPTCHA] Blocked: score=${captchaData.score}, email=${email}`);
      return NextResponse.json({ error: "Verification failed. Please try again." }, { status: 403 });
    }
    console.log(`[reCAPTCHA] Passed: score=${captchaData.score}, email=${email}`);
  }

  const baseUrl = process.env.NEXT_PUBLIC_BASE_URL || "https://randandcents.co.za";

  const html = `
    <div style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:500px;margin:0 auto;padding:20px;">
      <div style="text-align:center;margin-bottom:24px;">
        <h1 style="color:#0d4f4f;font-size:24px;margin:0;">Rands and Sense</h1>
      </div>

      <div style="background:#f0f7f5;border-radius:12px;padding:24px;">
        <p style="color:#2C2C2C;font-size:15px;margin:0 0 16px;">Hey!</p>
        <p style="color:#2C2C2C;font-size:15px;margin:0 0 8px;">Here's your free 7-day budget planner. Hope you like it!</p>

        <div style="text-align:center;padding:20px 0;">
          <a href="${baseUrl}/downloads/free-7-day-planner.pdf" style="display:inline-block;padding:14px 36px;background:#e94560;color:white;border-radius:8px;text-decoration:none;font-weight:600;font-size:16px;">Download Your Planner</a>
        </div>

        <p style="color:#2C2C2C;font-size:14px;margin:0 0 8px;">Quick tips to get started:</p>
        <ol style="color:#6b7280;font-size:13px;padding-left:20px;margin:0 0 16px;">
          <li style="margin-bottom:4px;">Print it out or open it in any PDF app</li>
          <li style="margin-bottom:4px;">Write down everything you spend for 7 days</li>
          <li>Check your totals at the end — you'll be surprised</li>
        </ol>

        <p style="color:#2C2C2C;font-size:14px;margin:16px 0 0;">If anything doesn't work or you have questions, just <a href="https://wa.me/27615295698" style="color:#25D366;font-weight:600;text-decoration:none;">WhatsApp us</a> — we're here to help.</p>
      </div>

      <div style="margin-top:24px;padding:16px;background:#fff;border:1px solid #e5e7eb;border-radius:12px;text-align:center;">
        <p style="color:#0d4f4f;font-size:14px;font-weight:600;margin:0 0 8px;">Stay tuned!</p>
        <p style="color:#6b7280;font-size:13px;margin:0;">We're putting the finishing touches on our full range of budget planners — debt trackers, savings goals, couples planners, and more. You'll be the first to know when they drop.</p>
      </div>

      <div style="text-align:center;margin-top:24px;">
        <p style="color:#6b7280;font-size:11px;">randandcents.co.za</p>
      </div>
    </div>
  `;

  try {
    const { data, error } = await resend.emails.send({
      from: "Rands and Sense <hello@randandcents.co.za>",
      to: email,
      subject: "Your free budget planner is here!",
      html,
    });

    if (error) {
      console.error("Resend error:", error);
      return NextResponse.json({ error: "Failed to send" }, { status: 500 });
    }

    // Log marketing opt-in
    if (marketing) {
      console.log(`[Marketing opt-in] ${email}`);
      // TODO: Add to Resend Audience when set up
    }

    return NextResponse.json({ success: true, id: data?.id });
  } catch (err) {
    console.error("Email error:", err);
    return NextResponse.json({ error: "Failed to send" }, { status: 500 });
  }
}
