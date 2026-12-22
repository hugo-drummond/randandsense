import type { Metadata } from "next";

export const metadata: Metadata = { title: "Privacy policy | Rands and Sense", alternates: { canonical: "/privacy" } };

export default function PrivacyPage() {
  return (
    <div className="wrap prose-page max-w-[56rem] py-14 lg:py-20">
      <h1>Privacy Policy</h1>
      <p>Last updated: December 2026</p>

      <div className="mt-4">
        <section>
          <h2>Who we are</h2>
          <p>Rands and Sense (randandcents.co.za) is a South African digital product business selling budget planners and financial trackers.</p>
        </section>

        <section>
          <h2>What we collect</h2>
          <p>We collect your email address when you download our free planner or make a purchase. If you opt in to marketing, we store your preference. We do not collect passwords, ID numbers, or banking details.</p>
        </section>

        <section>
          <h2>How we use your data</h2>
          <ul>
            <li>To send you the product you purchased or requested</li>
            <li>To send marketing emails (only if you opted in)</li>
            <li>To process payments via Yoco (we never see your card details)</li>
          </ul>
        </section>

        <section>
          <h2>Third parties</h2>
          <p>We use Yoco for payments, Resend for sending email and keeping our mailing list, Vercel for hosting and visitor statistics, and Google Analytics for anonymous site usage data. None of these parties receive your data for their own marketing purposes.</p>
        </section>

        <section>
          <h2>Your rights (POPIA)</h2>
          <p>Under the Protection of Personal Information Act (POPIA), you have the right to access, correct, or delete your personal data. To make a request, email <a href="mailto:hello@randandcents.co.za" className="link">hello@randandcents.co.za</a>.</p>
        </section>

        <section>
          <h2>Data deletion</h2>
          <p>To request deletion of your data, contact us at <a href="mailto:hello@randandcents.co.za" className="link">hello@randandcents.co.za</a>. We will delete your data within 30 days.</p>
        </section>

        <section>
          <h2>Cookies</h2>
          <p>We use Google Analytics and Google reCAPTCHA which set cookies. These are used for site analytics and spam protection only. Vercel Analytics counts visits without cookies.</p>
        </section>

        <section>
          <h2>Contact</h2>
          <p>Rands and Sense<br />Email: <a href="mailto:hello@randandcents.co.za" className="link">hello@randandcents.co.za</a></p>
        </section>
      </div>
    </div>
  );
}
