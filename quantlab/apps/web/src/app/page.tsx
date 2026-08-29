export default function HomePage() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center bg-background px-4">
      <div className="mx-auto max-w-3xl text-center">
        {/* Logo / Badge */}
        <div className="mb-8 inline-flex items-center rounded-full border border-border bg-muted px-4 py-1.5 text-sm text-muted-foreground">
          <span className="mr-2 h-2 w-2 rounded-full bg-green-500" />
          v0.1.0 – Repository Bootstrap
        </div>

        {/* Headline */}
        <h1 className="mb-4 text-5xl font-bold tracking-tight text-foreground sm:text-6xl">
          Quant
          <span className="text-blue-600">Lab</span>
        </h1>

        <p className="mb-8 text-xl text-muted-foreground">
          Quantitative Research &amp; Algorithmic Trading Platform
        </p>

        {/* Status grid */}
        <div className="mb-10 grid grid-cols-1 gap-4 sm:grid-cols-3">
          <StatusCard label="Frontend" status="Next.js 15" ok />
          <StatusCard label="Backend" status="FastAPI (Python)" ok />
          <StatusCard label="CI Pipeline" status="GitHub Actions" ok />
        </div>

        {/* Notice */}
        <p className="text-sm text-muted-foreground">
          M003 – Repository Bootstrap complete. No business logic implemented.
        </p>
      </div>
    </main>
  );
}

interface StatusCardProps {
  label: string;
  status: string;
  ok: boolean;
}

function StatusCard({ label, status, ok }: StatusCardProps) {
  return (
    <div className="rounded-lg border border-border bg-card p-4 text-left shadow-sm">
      <div className="mb-1 flex items-center gap-2">
        <span
          className={`h-2 w-2 rounded-full ${ok ? "bg-green-500" : "bg-red-500"}`}
          aria-hidden="true"
        />
        <span className="text-sm font-semibold text-foreground">{label}</span>
      </div>
      <p className="text-xs text-muted-foreground">{status}</p>
    </div>
  );
}
