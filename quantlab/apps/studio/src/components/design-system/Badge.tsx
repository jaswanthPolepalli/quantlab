import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium tracking-wide transition-colors",
  {
    variants: {
      variant: {
        default:
          "bg-[var(--color-surface-3)] text-[var(--color-text-primary)] border border-[var(--color-border)]",
        brand:
          "bg-[var(--color-brand-500)]/15 text-[var(--color-brand-300)] border border-[var(--color-brand-500)]/30",
        success:
          "bg-[var(--color-success)]/15 text-[var(--color-success)] border border-[var(--color-success)]/30",
        warning:
          "bg-[var(--color-warning)]/15 text-[var(--color-warning)] border border-[var(--color-warning)]/30",
        error:
          "bg-[var(--color-error)]/15 text-[var(--color-error)] border border-[var(--color-error)]/30",
        info:
          "bg-[var(--color-info)]/15 text-[var(--color-info)] border border-[var(--color-info)]/30",
        outline:
          "border border-[var(--color-border)] text-[var(--color-text-secondary)] bg-transparent",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ className, variant, children, ...props }: BadgeProps) {
  return (
    <span className={cn(badgeVariants({ variant }), className)} {...props}>
      {children}
    </span>
  );
}

// ── Status Badge ─────────────────────────────────────────────────────────────

type StatusVariant = "dot" | "pill";

interface StatusBadgeProps {
  status: string;
  variant?: StatusVariant;
  className?: string;
}

const STATUS_MAP: Record<
  string,
  { label: string; badge: BadgeProps["variant"] }
> = {
  // Experiment
  draft: { label: "Draft", badge: "outline" },
  running: { label: "Running", badge: "brand" },
  completed: { label: "Completed", badge: "success" },
  failed: { label: "Failed", badge: "error" },
  archived: { label: "Archived", badge: "default" },
  paused: { label: "Paused", badge: "warning" },
  // Validation
  pending: { label: "Pending", badge: "outline" },
  in_review: { label: "In Review", badge: "info" },
  passed: { label: "Passed", badge: "success" },
  conditionally_passed: { label: "Conditional", badge: "warning" },
  // Dataset
  active: { label: "Active", badge: "success" },
  processing: { label: "Processing", badge: "brand" },
  degraded: { label: "Degraded", badge: "error" },
  // Knowledge
  hypothesis: { label: "Hypothesis", badge: "outline" },
  theory: { label: "Theory", badge: "info" },
  established: { label: "Established", badge: "success" },
  refuted: { label: "Refuted", badge: "error" },
  // Report
  published: { label: "Published", badge: "success" },
};

export function StatusBadge({
  status,
  variant = "pill",
  className,
}: StatusBadgeProps) {
  const config = STATUS_MAP[status] ?? { label: status, badge: "default" as const };

  if (variant === "dot") {
    return (
      <span className={cn("inline-flex items-center gap-1.5", className)}>
        <span
          className={cn(
            "h-1.5 w-1.5 rounded-full",
            config.badge === "success" && "bg-[var(--color-success)]",
            config.badge === "error" && "bg-[var(--color-error)]",
            config.badge === "warning" && "bg-[var(--color-warning)]",
            config.badge === "brand" && "bg-[var(--color-brand-400)] animate-pulse",
            config.badge === "info" && "bg-[var(--color-info)]",
            (config.badge === "default" || config.badge === "outline") &&
              "bg-[var(--color-text-tertiary)]"
          )}
        />
        <span className="text-xs text-[var(--color-text-secondary)]">
          {config.label}
        </span>
      </span>
    );
  }

  return (
    <Badge variant={config.badge} className={className}>
      {config.label}
    </Badge>
  );
}
