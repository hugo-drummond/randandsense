export default function PrivacyPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-16 sm:px-6">
      <h1 className="text-3xl font-bold text-[var(--primary)]">Privacy Policy</h1>
      <p className="mt-2 text-sm text-[var(--text-light)]">Last updated: April 2026</p>

      <div className="mt-8 space-y-6 text-sm text-[var(--text-light)] leading-relaxed">
        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Who we are</h2>
          <p>Rands and Sense (randandcents.co.za) is a South African digital product business selling budget planners and financial trackers.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">What we collect</h2>
          <p>We collect your email address when you download our free planner or make a purchase. If you opt in to marketing, we store your preference. We do not collect passwords, ID numbers, or banking details.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">How we use your data</h2>
          <ul className="list-disc pl-5 space-y-1">
            <li>To send you the product you purchased or requested</li>
            <li>To send marketing emails (only if you opted in)</li>
            <li>To process payments via Yoco (we never see your card details)</li>
          </ul>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Third parties</h2>
          <p>We use Yoco for payments, Resend for email delivery, Vercel for hosting, and Google Analytics for anonymous site usage data. None of these parties receive your data for their own marketing purposes.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Your rights (POPIA)</h2>
          <p>Under the Protection of Personal Information Act (POPIA), you have the right to access, correct, or delete your personal data. To make a request, WhatsApp us at 061 529 5698 or email hello@randandcents.co.za.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Data deletion</h2>
          <p>To request deletion of your data, contact us at hello@randandcents.co.za. We will delete your data within 30 days.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Cookies</h2>
          <p>We use Google Analytics and Google reCAPTCHA which set cookies. These are used for site analytics and spam protection only.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Contact</h2>
          <p>Rands and Sense<br />Email: hello@randandcents.co.za<br />WhatsApp: 061 529 5698</p>
        </section>
      </div>
    </div>
  );
}
