import { cn } from "@/lib/utils";
import type { ReactNode } from "react";

interface EmptyStateProps {
  icon?: ReactNode;
  title: string;
  description?: string;
  action?: ReactNode;
  className?: string;
  compact?: boolean;
}

export function EmptyState({
  icon,
  title,
  description,
  action,
  className,
  compact = false,
}: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center text-center",
        compact ? "py-8 px-4" : "py-20 px-8",
        className
      )}
    >
      {icon && (
        <div className="mb-4 text-[var(--color-text-disabled)] opacity-60">
          {icon}
        </div>
      )}
      <h3 className="text-sm font-semibold text-[var(--color-text-secondary)]">
        {title}
      </h3>
      {description && (
        <p className="mt-1.5 max-w-xs text-xs text-[var(--color-text-tertiary)] leading-relaxed">
          {description}
        </p>
      )}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function ErrorState({
  message,
  onRetry,
  className,
}: {
  message?: string;
  onRetry?: () => void;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center py-16 text-center",
        className
      )}
    >
      <div className="mb-3 h-10 w-10 rounded-full bg-[var(--color-error)]/10 flex items-center justify-center">
        <svg
          className="h-5 w-5 text-[var(--color-error)]"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          strokeWidth={2}
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M12 9v3m0 3h.01M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"
          />
        </svg>
      </div>
      <h3 className="text-sm font-semibold text-[var(--color-text-secondary)]">
        Something went wrong
      </h3>
      <p className="mt-1 text-xs text-[var(--color-text-tertiary)]">
        {message ?? "Failed to load data. Please try again."}
      </p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="mt-4 text-xs text-[var(--color-brand-400)] hover:underline"
        >
          Try again
        </button>
      )}
    </div>
  );
}
