import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import type { ReactNode } from "react";
import { Footer } from "@/components/footer";
import { Header } from "@/components/header";
import { MainAction } from "@/components/ui";
import { Wipe } from "@/components/wipe";
import { SITE_NAME, SITE_URL } from "@/lib/site";
import "./styles/base.css";
import "./styles/parts.css";
import "./styles/pages.css";

const text = localFont({
  variable: "--font-text",
  display: "swap",
  src: [
    { path: "../public/fonts/titillium-400.woff2", weight: "400" },
    { path: "../public/fonts/titillium-600.woff2", weight: "600" },
    { path: "../public/fonts/titillium-bold.woff2", weight: "700" },
  ],
});
const title = localFont({ variable: "--font-title", display: "swap", src: "../public/fonts/titillium-title.woff2" });

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: SITE_NAME, template: `%s | ${SITE_NAME}` },
  applicationName: SITE_NAME,
  alternates: { types: { "application/rss+xml": "/feed.xml" } },
};
export const viewport: Viewport = { themeColor: "#0c0e12", colorScheme: "dark" };

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={`${text.variable} ${title.variable}`}>
      <body>
        <Header action={<MainAction />} />
        <main id="main">{children}</main>
        <Footer />
        <Wipe />
      </body>
    </html>
  );
}
