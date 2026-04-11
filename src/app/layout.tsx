import type { Metadata } from "next";
import { Geist } from "next/font/google";
import "./globals.css";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import WhatsAppButton from "@/components/WhatsAppButton";
import { BasketProvider } from "@/context/BasketContext";

const geist = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Rands and Cents — Budget Planners for South Africa",
  description: "Digital budget planners and trackers in Rands. Works with GoodNotes, OneNote, Notability, or print at home. Get your money sorted.",
  openGraph: {
    title: "Rands and Cents",
    description: "Digital budget planners for South Africans who want to get their money sorted.",
    type: "website",
    images: [{ url: "/images/og-image.png", width: 1200, height: 630 }],
  },
  metadataBase: new URL("https://randandcents.co.za"),
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${geist.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col">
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
