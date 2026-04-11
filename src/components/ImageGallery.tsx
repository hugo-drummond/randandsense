"use client";

import Image from "next/image";
import { useState } from "react";

export default function ImageGallery({ images, alt }: { images: string[]; alt: string }) {
  const [selected, setSelected] = useState(0);

  return (
    <div className="flex gap-3">
      {/* Vertical thumbnails — left strip */}
      <div className="hidden flex-col gap-2 sm:flex" style={{ width: "60px" }}>
        {images.map((img, i) => (
          <button
            key={i}
            onClick={() => setSelected(i)}
            className={`relative overflow-hidden rounded-lg border-2 transition-all ${
              i === selected
                ? "border-[var(--accent)] shadow-md"
                : "border-[var(--card-border)] hover:border-gray-300"
            }`}
            style={{ aspectRatio: "8.5/11", width: "60px" }}
          >
            <Image
              src={img}
              alt={`${alt} — thumbnail ${i + 1}`}
              fill
              className="object-contain"
              sizes="60px"
            />
          </button>
        ))}
      </div>

      {/* Main image */}
      <div className="relative flex-1 overflow-hidden rounded-2xl border border-[var(--card-border)] bg-white" style={{ aspectRatio: "4/5", maxHeight: "560px" }}>
        <Image
          src={images[selected]}
          alt={`${alt} — page ${selected + 1}`}
          fill
          className="object-contain"
          sizes="(max-width: 1024px) 100vw, 500px"
          priority
        />
      </div>

      {/* Mobile thumbnails — horizontal below */}
      <div className="mt-3 grid grid-cols-5 gap-2 sm:hidden">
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
              sizes="60px"
            />
          </button>
        ))}
      </div>
    </div>
  );
}
