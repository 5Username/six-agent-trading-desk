export const metadata = {
  title: "Trading Desk Dashboard",
  description: "Six-agent Grok trading desk monitor",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
