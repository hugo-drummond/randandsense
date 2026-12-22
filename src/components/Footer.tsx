import Link from "next/link";
import Logo from "@/components/Logo";
import { EMAIL, SOCIALS } from "@/lib";

const cols = [
  { title: "Planners", links: [["All planners", "/products"], ["Free 7-day planner", "/free"], ["Find your planner", "/quiz"]] },
  { title: "Help", links: [["Start here", "/start"], ["Questions", "/faq"], ["About", "/about"], ["Privacy", "/privacy"], ["Terms", "/terms"]] },
];

export default function Footer() {
  return (
    <footer className="on-ink mt-auto bg-ink text-white">
      <div className="wrap grid grid-cols-2 gap-10 py-14 lg:grid-cols-[1.7fr_1fr_1fr_1fr]">
        <div className="col-span-2 lg:col-span-1">
          <Logo onInk />
          <p className="mt-4 max-w-[34ch] text-white/75">Budget planners in rand, made in South Africa.</p>
          <p className="mt-4">
            Questions? Email{" "}
            <a href={`mailto:${EMAIL}`} className="link break-all">{EMAIL}</a>
          </p>
        </div>
        {cols.map((c) => (
          <nav key={c.title} aria-label={c.title}>
            <h2 className="!text-base">{c.title}</h2>
            <ul className="mt-2">
              {c.links.map(([label, href]) => <li key={href}><Link href={href} className="inline-block py-1.5 text-white/75 hover:text-white hover:underline">{label}</Link></li>)}
            </ul>
          </nav>
        ))}
        <nav aria-label="Watch the videos">
          <h2 className="!text-base">Watch the videos</h2>
          <ul className="mt-2">
            {SOCIALS.map((s) => <li key={s.name}><a href={s.href} target="_blank" rel="noopener noreferrer" className="inline-block py-1.5 text-white/75 hover:text-white hover:underline">{s.name}</a></li>)}
          </ul>
        </nav>
      </div>
      <p className="wrap pb-8 text-sm text-white/65">&copy; {new Date().getFullYear()} Drummond Holdings, trading as Rands and Sense. We make planning tools and don&apos;t give financial advice.</p>
    </footer>
  );
}
