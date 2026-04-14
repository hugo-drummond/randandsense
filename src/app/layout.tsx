import type { Metadata } from "next";
import { Geist } from "next/font/google";
import Script from "next/script";
import "./globals.css";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import WhatsAppButton from "@/components/WhatsAppButton";
import { BasketProvider } from "@/context/BasketContext";

const geist = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Rands and Sense — Budget Planners for South Africa",
  description: "Digital budget planners and trackers in Rands. Works with GoodNotes, OneNote, Notability, or print at home. Get your money sorted.",
  openGraph: {
    title: "Rands and Sense",
    description: "Digital budget planners for South Africans who want to get their money sorted.",
    type: "website",
    url: "https://randandcents.co.za",
    images: [{ url: "/images/og-image.png", width: 1200, height: 630 }],
  },
  metadataBase: new URL("https://randandcents.co.za"),
  alternates: { canonical: "/" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${geist.variable} h-full antialiased`}>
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
              logo: "https://randandcents.co.za/images/logo-sm.png",
              description: "Digital budget planners for South Africans. Download instantly, priced in Rands.",
              contactPoint: {
                "@type": "ContactPoint",
                contactType: "customer support",
                telephone: "+27615295698",
                availableLanguage: "English",
              },
              sameAs: [
                "https://www.tiktok.com/@randandsense",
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
          <WhatsAppButton />
        </BasketProvider>
      </body>
    </html>
  );
}
