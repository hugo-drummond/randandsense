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

  // Written like a note from a person on purpose: cards, buttons, "free" subjects and receipt-style
  // wording ("you asked for", "if the link doesn't work") land in Gmail's Promotions or Updates tab.
  const paragraphs = [
    "Hi there,",
    "Thanks for trying the planner. You can open it here: {link}",
    "The trick is to write down the small stuff too. The R25 coffee, the airtime, the bank fee you didn't notice. Do that for a week, add it up on day 7, and it's usually pretty clear where the money is going.",
    "How far does your money usually get you, the 15th or the 20th? Reply and tell me, it helps me decide what to make next.",
    ...(marketing === true
      ? ["I'll also send you a budget tip now and then, since you ticked the box. Just reply \"stop\" if you've had enough."]
      : []),
    "Good luck this week,\nRands and Sense",
  ];
  const text = paragraphs.join("\n\n").replace("{link}", link);
  const html = paragraphs
    .map((p) => `<p>${p.replace("{link}", `<a href="${link}">7-day planner</a>`).replace("\n", "<br>")}</p>`)
    .join("\n");

  try {
    const { data, error } = await resend.emails.send({
      from: FROM,
      to: email,
      subject: "Where your money goes this week",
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
