import Link from "next/link";
import { Button } from "@/components/design-system/Button";

export default function NotFound() {
  return (
    <div className="flex h-full items-center justify-center">
      <div className="text-center space-y-4">
        <p className="text-7xl font-black text-[var(--color-text-disabled)] tracking-tighter">
          404
        </p>
        <h2 className="text-xl font-bold text-[var(--color-text-primary)]">
          Page not found
        </h2>
        <p className="text-sm text-[var(--color-text-tertiary)]">
          The page you're looking for doesn't exist or has been moved.
        </p>
        <Link href="/">
          <Button variant="primary" size="md">
            Return to Dashboard
          </Button>
        </Link>
      </div>
    </div>
  );
}
