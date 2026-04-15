import Link from "next/link";

export default function Footer() {
  return (
    <footer className="mt-auto bg-[var(--primary)] text-gray-400">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6">
        <div className="grid gap-8 sm:grid-cols-3">
          <div>
            <h3 className="text-lg font-bold text-white">Rands and Sense</h3>
            <p className="mt-2 text-sm">Budget planners for South Africans who want to get their money sorted.</p>
          </div>
          <div>
            <h4 className="font-semibold text-white">Quick Links</h4>
            <ul className="mt-2 space-y-2 text-sm">
              <li><Link href="/products" className="hover:text-white">All Products</Link></li>
              <li><Link href="/free" className="hover:text-white">Free Planner</Link></li>
              <li><Link href="/quiz" className="hover:text-white">Budget Quiz</Link></li>
              <li><Link href="/faq" className="hover:text-white">FAQ</Link></li>
              <li><Link href="/about" className="hover:text-white">About</Link></li>
              <li><Link href="/privacy" className="hover:text-white">Privacy Policy</Link></li>
              <li><Link href="/terms" className="hover:text-white">Terms of Service</Link></li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold text-white">Follow Us</h4>
            <ul className="mt-2 space-y-2 text-sm">
              <li><a href="https://www.instagram.com/randsandcent/" target="_blank" rel="noopener noreferrer" className="hover:text-white">Instagram</a></li>
              <li><a href="https://www.facebook.com/profile.php?id=61573251336063" target="_blank" rel="noopener noreferrer" className="hover:text-white">Facebook</a></li>
              <li><a href="https://www.tiktok.com/@randandsense" target="_blank" rel="noopener noreferrer" className="hover:text-white">TikTok</a></li>
            </ul>
            <p className="mt-4 text-sm">WhatsApp: <a href="https://wa.me/27615295698" className="hover:text-white">061 529 5698</a></p>
          </div>
        </div>
        <div className="mt-8 border-t border-white/10 pt-6 text-center text-xs text-gray-500">&copy; {new Date().getFullYear()} Drummond Holdings. Trading as Rands and Sense. All rights reserved.</div>
      </div>
    </footer>
  );
}
