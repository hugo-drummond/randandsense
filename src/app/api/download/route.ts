import { NextRequest, NextResponse } from "next/server";
import crypto from "crypto";
import { getProduct } from "@/data/products";

/**
 * Paid product delivery.
 *
 * The PDFs are deliberately NOT stored in `public/`. Anything under `public/`
 * is served statically by filename, and because the filenames are the product
 * slugs they were trivially guessable — which bypassed this route entirely and
 * made every paid planner a free download.
 *
 * They now live in private storage and are fetched server-side only after the
 * signed token has been verified, so the bytes never have a public URL.
 */

const SECRET = process.env.DOWNLOAD_SECRET;
const STORAGE_BASE = process.env.DOWNLOADS_BASE_URL;
const STORAGE_TOKEN = process.env.DOWNLOADS_AUTH_TOKEN;

type TokenData = { slug: string; email: string; expires: number };

function verifyToken(token: string): TokenData | null {
  if (!SECRET) return null; // unset secret must never validate anything

  try {
    const [payload, sig] = token.split(".");
    if (!payload || !sig) return null;

    const expected = crypto.createHmac("sha256", SECRET).update(payload).digest("hex");

    // constant-time compare — a plain !== leaks signature bytes through timing
    const a = Buffer.from(sig, "hex");
    const b = Buffer.from(expected, "hex");
    if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return null;

    const data = JSON.parse(Buffer.from(payload, "base64url").toString()) as TokenData;
    if (Date.now() > data.expires) return null;
    return data;
  } catch {
    return null;
  }
}

/** Issue a 48-hour download token. Called after payment is confirmed. */
export function generateDownloadToken(slug: string, email: string): string {
  if (!SECRET) {
    throw new Error("DOWNLOAD_SECRET is not set — refusing to issue a download token");
  }

  const payload = { slug, email, expires: Date.now() + 48 * 60 * 60 * 1000 };
  const encoded = Buffer.from(JSON.stringify(payload)).toString("base64url");
  const sig = crypto.createHmac("sha256", SECRET).update(encoded).digest("hex");
  return `${encoded}.${sig}`;
}

export async function GET(req: NextRequest) {
  if (!SECRET || !STORAGE_BASE) {
    console.error("Download route misconfigured: DOWNLOAD_SECRET or DOWNLOADS_BASE_URL is unset");
    return NextResponse.json(
      { error: "Downloads are temporarily unavailable. Email hello@randandcents.co.za and we'll send your file." },
      { status: 503 },
    );
  }

  const token = req.nextUrl.searchParams.get("token");
  if (!token) {
    return NextResponse.json({ error: "Missing download token" }, { status: 400 });
  }

  const data = verifyToken(token);
  if (!data) {
    return NextResponse.json(
      { error: "Invalid or expired download link. Email hello@randandcents.co.za for help." },
      { status: 403 },
    );
  }

  const product = getProduct(data.slug);
  if (!product) {
    return NextResponse.json({ error: "Product not found" }, { status: 404 });
  }

  // Only reachable with a valid token, so the slug is trusted at this point —
  // but strip path characters anyway rather than relying on that.
  const safeSlug = data.slug.replace(/[^a-z0-9-]/gi, "");

  const upstream = await fetch(`${STORAGE_BASE.replace(/\/$/, "")}/${safeSlug}.pdf`, {
    headers: STORAGE_TOKEN ? { Authorization: `Bearer ${STORAGE_TOKEN}` } : {},
    cache: "no-store",
  });

  if (!upstream.ok) {
    console.error(`Download fetch failed for ${safeSlug}: ${upstream.status}`);
    return NextResponse.json(
      { error: "We couldn't retrieve your file. Email hello@randandcents.co.za and we'll send it over." },
      { status: 502 },
    );
  }

  const buyer = data.email.split("@")[0].replace(/[^a-z0-9-]/gi, "");

  return new NextResponse(upstream.body, {
    headers: {
      "Content-Type": "application/pdf",
      "Content-Disposition": `attachment; filename="${product.slug}-${buyer}.pdf"`,
      "Cache-Control": "no-store",
    },
  });
}
