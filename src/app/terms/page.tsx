export default function TermsPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-16 sm:px-6">
      <h1 className="text-3xl font-bold text-[var(--primary)]">Terms of Service</h1>
      <p className="mt-2 text-sm text-[var(--text-light)]">Last updated: April 2026</p>

      <div className="mt-8 space-y-6 text-sm text-[var(--text-light)] leading-relaxed">
        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Products</h2>
          <p>Rands and Sense sells digital PDF budget planners. All products are delivered electronically via email and direct download. No physical products are shipped.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Pricing</h2>
          <p>All prices are in South African Rands (ZAR) and include VAT where applicable. Prices may change without notice.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Payments</h2>
          <p>Payments are processed securely via Yoco. We do not store your card details.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Refunds</h2>
          <p>We offer a 7-day money-back guarantee. If you are not satisfied with your purchase, contact us within 7 days for a full refund. Refunds are not available if the product has been downloaded.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Usage</h2>
          <p>Products are for personal use only. You may not resell, redistribute, or share purchased products. You may print copies for your own use.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Free planner</h2>
          <p>The free 7-day budget planner is provided at no cost. We may send you a single email with your download link. Marketing emails are only sent if you opt in.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Limitation of liability</h2>
          <p>Our planners are educational tools. We are not financial advisors. Any financial decisions you make are your own responsibility.</p>
        </section>

        <section>
          <h2 className="text-lg font-semibold text-[var(--primary)]">Contact</h2>
          <p>Rands and Sense is a product of Drummond Holdings.<br />Email: hello@randandcents.co.za<br />WhatsApp: 061 529 5698</p>
        </section>
      </div>
    </div>
  );
}
