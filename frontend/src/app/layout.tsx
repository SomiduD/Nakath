import type { Metadata } from "next";
import { Noto_Sans_Sinhala } from "next/font/google";
import "./globals.css";

const notoSansSinhala = Noto_Sans_Sinhala({
  subsets: ["sinhala", "latin"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-noto-sans-sinhala",
  display: "swap",
});

export const metadata: Metadata = {
  title: "ලංකා නැකැත් සහ කේන්දර | Sri Lankan Vedic Astrology & Horoscope",
  description:
    "100% නිවැරදි සිංහල ජ්‍යොතිෂය, කේන්දර සටහන් (ලග්න හා නවාංශක), පංචාංගය, දශා සහ විසි පොරොන්දම් — Swiss Ephemeris (Lahiri Ayanamsa)",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="si" className={notoSansSinhala.variable}>
      <body className="min-h-screen antialiased selection:bg-amber-200 selection:text-amber-950">
        {children}
      </body>
    </html>
  );
}
