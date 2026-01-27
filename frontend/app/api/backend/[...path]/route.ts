import { NextRequest, NextResponse } from 'next/server';

const BACKEND_URL = process.env.BACKEND_URL || "http://analysis-backend:8080";

async function handler(req: NextRequest, { params }: { params: { path: string[] } }) {
    const path = params.path.join('/');
    const url = `${BACKEND_URL}/${path}${req.nextUrl.search}`;

    try {
        const res = await fetch(url, {
            method: req.method,
            headers: {
                'Content-Type': 'application/json',
            },
            body: req.body,
            // @ts-ignore
            duplex: 'half'
        });

        const data = await res.json();
        return NextResponse.json(data, { status: res.status });
    } catch (error) {
        console.error("Proxy error:", error);
        return NextResponse.json({ error: "Backend unavailable" }, { status: 502 });
    }
}

export { handler as GET, handler as POST };
