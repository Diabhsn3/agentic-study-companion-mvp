import "./globals.css";
import type { ReactNode } from "react";

export const metadata = {
  title: "Agentic Study Companion",
  description: "Exam-style practice based on assessment patterns",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="font-sans">
        <div className="min-h-screen">{children}</div>
      </body>
    </html>
  );
}
