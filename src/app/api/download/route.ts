import { NextRequest, NextResponse } from "next/server";
import crypto from "crypto";
import { getProduct } from "@/data/products";
import fs from "fs";
import path from "path";

const SECRET = process.env.DOWNLOAD_SECRET || "${DOWNLOAD_SECRET}";

// Verify a signed download token
function verifyToken(token: string): { slug: string; email: string; expires: number } | null {
  try {
    const [payload, sig] = token.split(".");
    const expected = crypto.createHmac("sha256", SECRET).update(payload).digest("hex");
    if (sig !== expected) return null;

    const data = JSON.parse(Buffer.from(payload, "base64url").toString());
    if (Date.now() > data.expires) return null; // Expired
    return data;
  } catch {
    return null;
  }
}

// Generate a signed download token (called after payment)
export function generateDownloadToken(slug: string, email: string): string {
  const payload = {
    slug,
    email,
    expires: Date.now() + 48 * 60 * 60 * 1000, // 48 hours
  };
  const encoded = Buffer.from(JSON.stringify(payload)).toString("base64url");
  const sig = crypto.createHmac("sha256", SECRET).update(encoded).digest("hex");
  return `${encoded}.${sig}`;
}

export async function GET(req: NextRequest) {
  const token = req.nextUrl.searchParams.get("token");
  if (!token) {
    return NextResponse.json({ error: "Missing download token" }, { status: 400 });
  }

  const data = verifyToken(token);
  if (!data) {
    return NextResponse.json({ error: "Invalid or expired download link. Contact us on WhatsApp for help." }, { status: 403 });
  }

  const product = getProduct(data.slug);
  if (!product) {
    return NextResponse.json({ error: "Product not found" }, { status: 404 });
  }

  // Read the PDF
  const pdfPath = path.join(process.cwd(), "public", "downloads", `${data.slug}.pdf`);
  if (!fs.existsSync(pdfPath)) {
    return NextResponse.json({ error: "File not found" }, { status: 404 });
  }

  const pdfBuffer = fs.readFileSync(pdfPath);

  // Return PDF with buyer's email watermark in the filename
  // Full PDF watermarking would require a server-side PDF library
  // For now, the signed token + expiring link is the protection
  return new NextResponse(pdfBuffer, {
    headers: {
      "Content-Type": "application/pdf",
      "Content-Disposition": `attachment; filename="${product.slug}-${data.email.split("@")[0]}.pdf"`,
      "Cache-Control": "no-store",
    },
  });
}
