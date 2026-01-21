import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
    title: 'Marine-Twin | Maritime AI Solution',
    description: 'Advanced Graph-based RAG for ABS Maritime Regulatory Compliance',
}

export default function RootLayout({
    children,
}: {
    children: React.ReactNode
}) {
    return (
        <html lang="en">
            <body>{children}</body>
        </html>
    )
}
