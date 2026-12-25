import type { Metadata, Viewport } from "next";
import { Atkinson_Hyperlegible_Next } from "next/font/google";

import { PRODUCT_NAME, PROTOTYPE_NOTICE } from "@/lib/constants/notices";

import "./globals.css";

/** Designed so that similar characters (0 O, 1 l I) stay apart. Served from our own origin. */
const atkinson = Atkinson_Hyperlegible_Next({
  variable: "--font-atkinson",
  subsets: ["latin"],
  // Next.js has no measurements for this font and would warn on every build
  adjustFontFallback: false,
});

export const metadata: Metadata = {
  title: { default: PRODUCT_NAME, template: `%s | ${PRODUCT_NAME}` },
  description: PROTOTYPE_NOTICE,
  robots: { index: false, follow: false },
};

/** Colour of the header, which touches the browser bar on phones. */
export const viewport: Viewport = { themeColor: "#ffffff" };

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={atkinson.variable}>
      <body>{children}</body>
    </html>
  );
}
