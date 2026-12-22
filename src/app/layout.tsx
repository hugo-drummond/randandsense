import type { Metadata } from "next";
import { Dela_Gothic_One, Rethink_Sans } from "next/font/google";
import Script from "next/script";
import { Analytics } from "@vercel/analytics/next";
import "./globals.css";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import { BasketProvider } from "@/context/BasketContext";

const heading = Dela_Gothic_One({ variable: "--font-heading", weight: "400", subsets: ["latin"] });
const body = Rethink_Sans({ variable: "--font-body", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Rands and Sense: budget planners for South Africa",
  description: "Budget planners in rand that run from payday to payday. Start with the free 7-day planner. Print it at home or fill it in on your tablet.",
  openGraph: {
    title: "Rands and Sense",
    description: "Make your money last until the 25th. Budget planners in rand, made in South Africa.",
    type: "website",
    url: "https://randandcents.co.za",
    images: [{ url: "/images/og-image.png", width: 1200, height: 630 }],
  },
  metadataBase: new URL("https://randandcents.co.za"),
  alternates: { canonical: "/" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-ZA" className={`${heading.variable} ${body.variable} h-full`}>
      <head>
        <Script src="https://www.googletagmanager.com/gtag/js?id=G-YT8EK1NN82" strategy="afterInteractive" />
        <Script id="gtag-init" strategy="afterInteractive">{`
          window.dataLayer = window.dataLayer || [];
          function gtag(){dataLayer.push(arguments);}
          gtag('js', new Date());
          gtag('config', 'G-YT8EK1NN82');
        `}</Script>
      </head>
      <body className="min-h-full flex flex-col">
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              "@context": "https://schema.org",
              "@type": "Organization",
              name: "Rands and Sense",
              url: "https://randandcents.co.za",
              logo: "https://randandcents.co.za/images/brand/logo.png",
              description: "Digital budget planners for South Africans. Download instantly, priced in Rands.",
              contactPoint: {
                "@type": "ContactPoint",
                contactType: "customer support",
                email: "hello@randandcents.co.za",
                availableLanguage: "English",
              },
              sameAs: [
                "https://www.tiktok.com/@randsandsensesa",
                "https://www.youtube.com/@randsandsenseza",
                "https://www.instagram.com/randsandcent/",
                "https://www.facebook.com/profile.php?id=61573251336063",
              ],
            }),
          }}
        />
        <BasketProvider>
          <Header />
          <main className="flex-1">{children}</main>
          <Footer />
        </BasketProvider>
        <Analytics />
      </body>
    </html>
  );
}
