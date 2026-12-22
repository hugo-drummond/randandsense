import type { Metadata } from "next";

export const metadata: Metadata = { title: "Terms of service | Rands and Sense", alternates: { canonical: "/terms" } };

export default function TermsPage() {
  return (
    <div className="wrap prose-page max-w-[56rem] py-14 lg:py-20">
      <h1>Terms of Service</h1>
      <p>Last updated: December 2026</p>

      <div className="mt-4">
        <section>
          <h2>Products</h2>
          <p>Rands and Sense sells digital PDF budget planners. All products are delivered electronically via email and direct download. No physical products are shipped.</p>
        </section>

        <section>
          <h2>Pricing</h2>
          <p>All prices are in South African rand (ZAR) and include VAT where applicable. Prices may change without notice.</p>
        </section>

        <section>
          <h2>Payments</h2>
          <p>Payments are processed securely via Yoco. We do not store your card details.</p>
        </section>

        <section>
          <h2>Refunds</h2>
          <p>We offer a 7-day money-back guarantee. If you are not satisfied with your purchase, contact us within 7 days for a full refund. Refunds are not available if the product has been downloaded.</p>
        </section>

        <section>
          <h2>Usage</h2>
          <p>Products are for personal use only. You may not resell, redistribute, or share purchased products. You may print copies for your own use.</p>
        </section>

        <section>
          <h2>Free planner</h2>
          <p>The free 7-day budget planner is provided at no cost. We may send you a single email with your download link. Marketing emails are only sent if you opt in.</p>
        </section>

        <section>
          <h2>Limitation of liability</h2>
          <p>Our planners are educational tools. We are not financial advisors. Any financial decisions you make are your own responsibility.</p>
        </section>

        <section>
          <h2>Contact</h2>
          <p>Rands and Sense is a product of Drummond Holdings.<br />Email: <a href="mailto:hello@randandcents.co.za" className="link">hello@randandcents.co.za</a></p>
        </section>
      </div>
    </div>
  );
}
