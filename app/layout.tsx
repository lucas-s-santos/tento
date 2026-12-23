import type { Metadata, Viewport } from "next";
import { Geist } from "next/font/google";
import { Fraunces } from "next/font/google";
import "./globals.css";

// O next/font baixa a fonte no build e o próprio site serve o arquivo
const geist = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const fraunces = Fraunces({
  variable: "--font-fraunces",
  subsets: ["latin"],
  axes: ["SOFT"],
});

export const metadata: Metadata = {
  title: "Tento",
  description:
    "Placar de truco e outros jogos, num celular só em cima da mesa.",
};

// Cor da barra do navegador no celular e tela usando a área do notch
export const viewport: Viewport = {
  themeColor: "#0b0f0c",
  viewportFit: "cover",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="pt-BR"
      className={`${geist.variable} antialiased ${fraunces.variable}`}
    >
      <body className="bg-fundo text-texto flex min-h-dvh flex-col font-sans pt-[env(safe-area-inset-top)] pr-[env(safe-area-inset-right)] pb-[env(safe-area-inset-bottom)] pl-[env(safe-area-inset-left)]">
        {children}
      </body>
    </html>
  );
}
