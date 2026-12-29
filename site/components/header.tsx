"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { NAV } from "@/lib/site";

// on a phone the menu covers the page, so it has room for the whole site
const HOME = { href: "/", label: "Home", note: "The game on one page", phone: true };
const DOWNLOAD = { href: "/download/", label: "Download", note: "Release and requirements", phone: true };
const LINKS = [HOME, ...NAV.map((link) => ({ ...link, phone: false })), DOWNLOAD];

export function Header({ action }: { action: ReactNode }) {
  const path = usePathname();
  const [open, setOpen] = useState(false);
  const toggle = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!open) return;
    document.documentElement.classList.add("menu-open");
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      setOpen(false);
      toggle.current?.focus();
    };
    addEventListener("keydown", onKey);
    return () => {
      document.documentElement.classList.remove("menu-open");
      removeEventListener("keydown", onKey);
    };
  }, [open]);

  return (
    <header className={open ? "header header-open" : "header"}>
      <a className="skip" href="#main">Skip to content</a>
      <div className="wrap header-row">
        <Link className="header-logo" href="/" onClick={() => setOpen(false)}>
          <img src="/logo.webp" alt="Febbre Farina, home" width={1022} height={425} />
        </Link>
        <button ref={toggle} className="menu-button" type="button" aria-expanded={open} aria-controls="menu" onClick={() => setOpen(!open)}>
          <span className="menu-bars" aria-hidden="true" />
          {open ? "Close" : "Menu"}
        </button>
        <nav id="menu" className="menu" aria-label="Main">
          <ul>
            {LINKS.map(({ href, label, note, phone }) => (
              <li key={href} className={phone ? "menu-phone" : undefined}>
                <Link href={href} aria-current={(href === "/" ? path === href : path.startsWith(href)) ? "page" : undefined} onClick={() => setOpen(false)}>
                  <span>{label}</span>
                  <small className="menu-phone">{note}</small>
                </Link>
              </li>
            ))}
          </ul>
          <div onClick={() => setOpen(false)}>{action}</div>
        </nav>
      </div>
    </header>
  );
}
