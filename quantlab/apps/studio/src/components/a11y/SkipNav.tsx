"use client";

/**
 * SkipNav – keyboard-accessible "Skip to main content" link.
 *
 * Visible only on keyboard focus (sr-only pattern with focus override).
 * Moves focus to <main id="main-content" tabIndex={-1}>.
 *
 * WCAG 2.2 SC 2.4.1 Bypass Blocks (Level A)
 */
export function SkipNav() {
  return (
    <a
      href="#main-content"
      className={[
        // Visually hidden by default
        "sr-only",
        // Revealed when focused
        "focus:not-sr-only",
        "focus:fixed focus:top-3 focus:left-3 focus:z-[9999]",
        "focus:inline-flex focus:items-center focus:gap-2",
        "focus:h-10 focus:px-4",
        "focus:rounded-[var(--radius-md)]",
        "focus:bg-[var(--color-brand-500)] focus:text-white",
        "focus:text-sm focus:font-semibold",
        "focus:shadow-[var(--shadow-panel)]",
        "focus:outline-none",
        "focus:ring-2 focus:ring-white focus:ring-offset-2",
        "focus:ring-offset-[var(--color-brand-600)]",
        "transition-none",
      ].join(" ")}
    >
      Skip to main content
    </a>
  );
}
