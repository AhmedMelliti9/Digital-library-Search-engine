import Link from "next/link";
import { Suspense } from "react";
import SiteNav from "@/components/SiteNav";
import { navLinks } from "@/config/nav";

export default function SiteHeader() {
  return (
    <header className="sticky top-0 z-20 border-b border-zinc-200 bg-white/90 backdrop-blur">
      <div className="mx-auto flex w-full max-w-6xl items-center justify-between gap-4 px-4 py-3 sm:px-6">
        <Link href="/" className="flex items-center gap-2">
          <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-zinc-900 text-sm font-bold text-white">
            DL
          </span>
          <span className="hidden text-sm font-semibold tracking-tight text-zinc-900 sm:block">
            Digital Library
          </span>
        </Link>

        <Suspense
          fallback={
            <nav className="flex flex-wrap items-center justify-end gap-0.5 text-xs sm:gap-1 sm:text-sm">
              {navLinks.map((link) => (
                <span
                  key={link.href}
                  className="rounded-full px-2 py-1.5 font-medium text-zinc-600 sm:px-3"
                >
                  {link.label}
                </span>
              ))}
            </nav>
          }
        >
          <SiteNav />
        </Suspense>
      </div>
    </header>
  );
}
