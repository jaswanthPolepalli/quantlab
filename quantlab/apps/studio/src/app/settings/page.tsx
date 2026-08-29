"use client";

import { Sun, Moon, Monitor } from "lucide-react";
import { Card } from "@/components/design-system";
import { Button } from "@/components/design-system/Button";
import { useTheme } from "@/lib/hooks/useTheme";
import { CURRENT_USER } from "@/lib/mock/researchers";
import { Avatar } from "@/components/design-system/Avatar";
import { cn } from "@/lib/utils";
import type { Theme } from "@/types";

const THEME_OPTIONS: { value: Theme; icon: typeof Sun; label: string; description: string }[] = [
  {
    value: "dark",
    icon: Moon,
    label: "Dark",
    description: "Optimised for low-light research environments.",
  },
  {
    value: "light",
    icon: Sun,
    label: "Light",
    description: "Clean white surface for presentation contexts.",
  },
  {
    value: "system",
    icon: Monitor,
    label: "System",
    description: "Follows your operating system preference.",
  },
];

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();

  return (
    <div className="p-6 space-y-8 max-w-[800px] mx-auto">
      <div>
        <h2 className="text-2xl font-bold text-[var(--color-text-primary)] tracking-tight">
          Settings
        </h2>
        <p className="text-sm text-[var(--color-text-tertiary)] mt-1">
          Manage your workspace preferences.
        </p>
      </div>

      {/* Profile */}
      <section className="space-y-3">
        <h3 className="text-xs font-semibold uppercase tracking-widest text-[var(--color-text-disabled)]">
          Profile
        </h3>
        <Card>
          <div className="flex items-center gap-4">
            <Avatar name={CURRENT_USER.name} size="lg" />
            <div>
              <p className="text-sm font-semibold text-[var(--color-text-primary)]">
                {CURRENT_USER.name}
              </p>
              <p className="text-xs text-[var(--color-text-tertiary)] mt-0.5">
                {CURRENT_USER.role}
              </p>
              <p className="text-xs text-[var(--color-text-disabled)] mt-0.5">
                {CURRENT_USER.email}
              </p>
            </div>
          </div>
        </Card>
      </section>

      {/* Appearance */}
      <section className="space-y-3">
        <h3 className="text-xs font-semibold uppercase tracking-widest text-[var(--color-text-disabled)]">
          Appearance
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          {THEME_OPTIONS.map((opt) => {
            const Icon = opt.icon;
            const selected = theme === opt.value;
            return (
              <button
                key={opt.value}
                onClick={() => setTheme(opt.value)}
                className={cn(
                  "text-left rounded-[var(--radius-lg)] border p-4 transition-all duration-150",
                  selected
                    ? "border-[var(--color-brand-500)] bg-[var(--color-brand-500)]/5 ring-1 ring-[var(--color-brand-500)]/20"
                    : "border-[var(--color-border)] bg-[var(--color-surface-1)] hover:bg-[var(--color-surface-2)]"
                )}
              >
                <Icon
                  size={20}
                  className={
                    selected
                      ? "text-[var(--color-brand-400)]"
                      : "text-[var(--color-text-tertiary)]"
                  }
                />
                <p
                  className={cn(
                    "text-sm font-semibold mt-2",
                    selected
                      ? "text-[var(--color-text-primary)]"
                      : "text-[var(--color-text-secondary)]"
                  )}
                >
                  {opt.label}
                </p>
                <p className="text-xs text-[var(--color-text-tertiary)] mt-0.5 leading-snug">
                  {opt.description}
                </p>
              </button>
            );
          })}
        </div>
      </section>

      {/* Keyboard shortcuts */}
      <section className="space-y-3">
        <h3 className="text-xs font-semibold uppercase tracking-widest text-[var(--color-text-disabled)]">
          Keyboard Shortcuts
        </h3>
        <Card padding="none">
          <div className="divide-y divide-[var(--color-border-subtle)]">
            {[
              { label: "Open command palette", keys: ["⌘", "K"] },
              { label: "Go to dashboard", keys: ["G", "D"] },
              { label: "Go to experiments", keys: ["G", "E"] },
              { label: "Toggle sidebar", keys: ["⌘", "\\"] },
              { label: "Focus search", keys: ["/"] },
            ].map((shortcut) => (
              <div
                key={shortcut.label}
                className="flex items-center justify-between px-4 py-2.5"
              >
                <span className="text-xs text-[var(--color-text-secondary)]">
                  {shortcut.label}
                </span>
                <div className="flex items-center gap-1">
                  {shortcut.keys.map((k) => (
                    <kbd
                      key={k}
                      className="inline-flex items-center rounded border border-[var(--color-border)] bg-[var(--color-surface-2)] px-1.5 py-0.5 text-[10px] font-mono font-medium text-[var(--color-text-secondary)]"
                    >
                      {k}
                    </kbd>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </Card>
      </section>

      {/* About */}
      <section className="space-y-3">
        <h3 className="text-xs font-semibold uppercase tracking-widest text-[var(--color-text-disabled)]">
          About
        </h3>
        <Card>
          <div className="space-y-2">
            {[
              { label: "Application", value: "QuantLab Studio" },
              { label: "Version", value: "0.1.0 (M011 Phase 1)" },
              { label: "Build", value: "2026-02-03" },
              { label: "Platform", value: "Next.js 15 + React 19" },
            ].map((row) => (
              <div key={row.label} className="flex items-center justify-between">
                <span className="text-xs text-[var(--color-text-tertiary)]">
                  {row.label}
                </span>
                <span className="text-xs font-medium text-[var(--color-text-secondary)] font-mono">
                  {row.value}
                </span>
              </div>
            ))}
          </div>
        </Card>
      </section>
    </div>
  );
}
