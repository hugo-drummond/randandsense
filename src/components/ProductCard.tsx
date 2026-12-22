import Link from "next/link";
import PlannerCover from "@/components/PlannerCover";
import { bundleSaving, type Product } from "@/data/products";

export default function ProductCard({ product }: { product: Product }) {
  const saving = bundleSaving(product);
  return (
    <Link href={`/products/${product.slug}`} className="group flex flex-col">
      <PlannerCover slug={product.slug} />
      <h3 className="mt-4 font-sans !text-[1.15rem] !font-bold group-hover:underline group-hover:decoration-r200 group-hover:decoration-[3px] group-hover:underline-offset-4">{product.name}</h3>
      <p className="mt-1.5 text-[0.95rem] leading-snug text-ink-soft">{product.shortDescription}</p>
      <p className="mt-2 font-bold">
        {product.displayPrice}
        {saving > 0 && <span className="font-medium text-r10">, saves you R{saving}</span>}
        {product.comingSoon && <span className="block text-[0.95rem] font-medium text-ink-soft">Coming soon</span>}
      </p>
    </Link>
  );
}
