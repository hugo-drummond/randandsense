"use client";

import { createContext, useContext, useState, useEffect, useCallback } from "react";
import type { Product } from "@/data/products";
import { products } from "@/data/products";

interface BasketItem {
  slug: string;
  qty: number;
}

interface BasketContextType {
  items: BasketItem[];
  addItem: (slug: string) => void;
  removeItem: (slug: string) => void;
  clearBasket: () => void;
  totalItems: number;
  totalPrice: number;
  getProduct: (slug: string) => Product | undefined;
}

const BasketContext = createContext<BasketContextType | null>(null);

export function BasketProvider({ children }: { children: React.ReactNode }) {
  const [items, setItems] = useState<BasketItem[]>([]);
  const [loaded, setLoaded] = useState(false);

  // Load from localStorage on mount
  useEffect(() => {
    const stored = localStorage.getItem("rs-basket");
    if (stored) {
      try { setItems(JSON.parse(stored)); } catch {}
    }
    setLoaded(true);
  }, []);

  // Save to localStorage on change
  useEffect(() => {
    if (loaded) localStorage.setItem("rs-basket", JSON.stringify(items));
  }, [items, loaded]);

  const addItem = useCallback((slug: string) => {
    setItems((prev) => {
      const existing = prev.find((i) => i.slug === slug);
      if (existing) return prev; // digital products — only 1 per item
      return [...prev, { slug, qty: 1 }];
    });
  }, []);

  const removeItem = useCallback((slug: string) => {
    setItems((prev) => prev.filter((i) => i.slug !== slug));
  }, []);

  const clearBasket = useCallback(() => setItems([]), []);

  const totalItems = items.length;
  const totalPrice = items.reduce((sum, item) => {
    const p = products.find((pr) => pr.slug === item.slug);
    return sum + (p?.price ?? 0);
  }, 0);

  const getProduct = useCallback((slug: string) => products.find((p) => p.slug === slug), []);

  return (
    <BasketContext.Provider value={{ items, addItem, removeItem, clearBasket, totalItems, totalPrice, getProduct }}>
      {children}
    </BasketContext.Provider>
  );
}

export function useBasket() {
  const ctx = useContext(BasketContext);
  if (!ctx) throw new Error("useBasket must be inside BasketProvider");
  return ctx;
}
