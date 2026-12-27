import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });

export const metadata: Metadata = {
  title: "Cybersecurity Dashboard — VulnScan + IntegrityGuard",
  description: "Dashboard unificado de relatórios VulnScan (Nuclei) e alertas IntegrityGuard (Wazuh)",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="pt-BR">
      <body className={`${inter.variable} font-skin antialiased`}>{children}</body>
    </html>
  );
}
