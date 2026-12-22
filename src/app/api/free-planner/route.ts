import { NextRequest, NextResponse } from "next/server";
import { Resend } from "resend";

const resend = new Resend(process.env.RESEND_API_KEY);
const FROM = "Rands and Sense <hello@randandcents.co.za>";

/** Adds someone who ticked the box to the Resend contact list. If that fails, emails us the address so it isn't lost. */
async function saveSignUp(email: string): Promise<boolean> {
  try {
    const { error } = await resend.contacts.create({ email, unsubscribed: false });
    if (!error) return true;
    console.error("[Sign-up] Contact not saved:", error.name, error.message);

    const note = await resend.emails.send({
      from: FROM,
      to: "hello@randandcents.co.za",
      subject: "New sign-up to add to the list",
      text: `${email} ticked "email me budget tips, and tell me when new planners are ready" but could not be added to the Resend contact list automatically. Please add them by hand.`,
    });
    if (!note.error) return true;
    console.error("[Sign-up] Fallback email failed:", note.error.name, note.error.message);
  } catch (err) {
    console.error("[Sign-up] Failed:", err);
  }
  return false;
}

export async function POST(req: NextRequest) {
  const { email, marketing, recaptchaToken } = await req.json();

  if (typeof email !== "string" || !email.includes("@")) {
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

  const link = `${baseUrl}/downloads/free-7-day-planner.pdf`;

  // Written as a plain letter on purpose: cards, buttons and "free" subjects land in Gmail's Promotions tab.
  const paragraphs = [
    "Hi,",
    "Here's the 7-day budget planner you asked for:",
    link,
    "Print it, or open it on your phone. For the next 7 days, write down everything you spend, even the small things. On day 7, add it up and see where the money went.",
    ...(marketing === true
      ? ["You also asked for budget tips, so I'll send you those, and tell you when new planners are ready. If you'd rather not get them, reply \"stop\"."]
      : []),
    "If the link doesn't work or you have a question, just reply to this email.",
    "Rands and Sense",
  ];
  const text = paragraphs.join("\n\n");
  const html = paragraphs
    .map((p) => `<p>${p === link ? `<a href="${link}">${link}</a>` : p}</p>`)
    .join("\n");

  try {
    const { data, error } = await resend.emails.send({
      from: FROM,
      to: email,
      subject: "Your 7-day budget planner",
      html,
      text,
    });

    if (error) {
      console.error("Resend error:", error);
      return NextResponse.json({ error: "Failed to send" }, { status: 500 });
    }

    // Only when they ticked the box themselves
    const subscribed = marketing === true ? await saveSignUp(email) : false;

    return NextResponse.json({ success: true, id: data?.id, subscribed });
  } catch (err) {
    console.error("Email error:", err);
    return NextResponse.json({ error: "Failed to send" }, { status: 500 });
  }
}
