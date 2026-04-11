"use client";

import Image from "next/image";
import { useState } from "react";

export default function ImageGallery({ images, alt }: { images: string[]; alt: string }) {
  const [selected, setSelected] = useState(0);

  return (
    <div>
      {/* Main image */}
      <div className="relative rounded-2xl bg-white border border-[var(--card-border)] overflow-hidden" style={{ aspectRatio: "8.5/11", maxHeight: "calc(100vh - 180px)" }}>
        <Image
          src={images[selected]}
          alt={`${alt} — page ${selected + 1}`}
          fill
          className="object-contain"
          sizes="(max-width: 1024px) 100vw, 60vw"
          priority
        />
      </div>

      {/* Thumbnails */}
      <div className="mt-3 grid grid-cols-5 gap-2">
        {images.map((img, i) => (
          <button
            key={i}
            onClick={() => setSelected(i)}
            className={`relative overflow-hidden rounded-lg border-2 transition-all ${
              i === selected
                ? "border-[var(--accent)] shadow-md"
                : "border-[var(--card-border)] hover:border-gray-300"
            }`}
            style={{ aspectRatio: "8.5/11" }}
          >
            <Image
              src={img}
              alt={`${alt} — thumbnail ${i + 1}`}
              fill
              className="object-contain"
              sizes="120px"
            />
          </button>
        ))}
      </div>
    </div>
  );
}
