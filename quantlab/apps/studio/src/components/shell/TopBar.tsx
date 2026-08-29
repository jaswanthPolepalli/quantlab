"use client";

import { usePathname } from "next/navigation";
import { Search, Bell, Sun, Moon, Monitor, ChevronDown } from "lucide-react";
import { motion, AnimatePresence, useReducedMotion } from "framer-motion";
import { useState, useRef, useEffect } from "react";
import { useUiStore } from "@/lib/store/ui";
import { useTheme } from "@/lib/hooks/useTheme";
import { Avatar } from "@/components/design-system/Avatar";
import { CURRENT_USER } from "@/lib/mock/researchers";
import { cn } from "@/lib/utils";
import type { Theme } from "@/types";

const SECTION_TITLES: Record<string, string> = {
  "/": "Dashboard",
  "/research": "Research",
  "/experiments": "Experiments",
  "/evidence": "Evidence",
  "/knowledge": "Knowledge",
  "/validation": "Validation",
  "/datasets": "Datasets",
  "/reports": "Reports",
  "/settings": "Settings",
};

function getTitle(pathname: string): string {
  const key = Object.keys(SECTION_TITLES)
    .sort((a, b) => b.length - a.length)
    .find((k) => (k === "/" ? pathname === "/" : pathname.startsWith(k)));
  return key ? (SECTION_TITLES[key] ?? "QuantLab Studio") : "QuantLab Studio";
}

const THEME_OPTIONS: { value: Theme; icon: typeof Sun; label: string }[] = [
  { value: "dark", icon: Moon, label: "Dark" },
  { value: "light", icon: Sun, label: "Light" },
  { value: "system", icon: Monitor, label: "System" },
];

export function TopBar() {
  const pathname = usePathname();
  const { setCommandOpen, notificationsPanelOpen, setNotificationsPanelOpen, notifications } =
    useUiStore();
  const { theme, setTheme } = useTheme();
  const [themeMenuOpen, setThemeMenuOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const shouldReduceMotion = useReducedMotion();

  // Refs for focus-return after menu close
  const themeButtonRef = useRef<HTMLButtonElement>(null);
  const notifButtonRef = useRef<HTMLButtonElement>(null);
  const userButtonRef = useRef<HTMLButtonElement>(null);

  const unread = notifications.filter((n) => !n.read).length;
  const title = getTitle(pathname);

  const ThemeIcon = THEME_OPTIONS.find((t) => t.value === theme)?.icon ?? Moon;

  const menuMotion = {
    initial: { opacity: 0, y: shouldReduceMotion ? 0 : -6, scale: shouldReduceMotion ? 1 : 0.97 },
    animate: { opacity: 1, y: 0, scale: 1 },
    exit: { opacity: 0, y: shouldReduceMotion ? 0 : -6, scale: shouldReduceMotion ? 1 : 0.97 },
    transition: { duration: shouldReduceMotion ? 0 : 0.12 },
  };

  // Close theme menu on Escape
  useEffect(() => {
    if (!themeMenuOpen) return;
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setThemeMenuOpen(false);
        themeButtonRef.current?.focus();
      }
    };
    document.addEventListener("keydown", handler);
    return () => document.removeEventListener("keydown", handler);
  }, [themeMenuOpen]);

  // Close user menu on Escape
  useEffect(() => {
    if (!userMenuOpen) return;
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setUserMenuOpen(false);
        userButtonRef.current?.focus();
      }
    };
    document.addEventListener("keydown", handler);
    return () => document.removeEventListener("keydown", handler);
  }, [userMenuOpen]);

  return (
    <header
      role="banner"
      className="flex h-[var(--spacing-topbar)] items-center border-b border-[var(--color-border-subtle)] bg-[var(--color-surface-1)]/80 glass px-4 gap-3 shrink-0"
    >
      {/* Page title */}
      <div className="flex-1 min-w-0">
        <h1 className="text-sm font-semibold text-[var(--color-text-primary)] truncate">
          {title}
        </h1>
      </div>

      {/* Command palette trigger */}
      <button
        onClick={() => setCommandOpen(true)}
        className={cn(
          "flex items-center gap-2 h-8 px-3 rounded-[var(--radius-md)]",
          "border border-[var(--color-border)] bg-[var(--color-surface-2)]",
          "text-xs text-[var(--color-text-tertiary)]",
          "hover:border-[var(--color-border)] hover:bg-[var(--color-surface-3)]",
          "transition-all duration-150 min-w-[200px] max-w-xs"
        )}
        aria-label="Open command palette"
        aria-keyshortcuts="Meta+k"
      >
        <Search size={12} className="shrink-0" aria-hidden="true" />
        <span className="flex-1 text-left">Search or run command…</span>
        <kbd
          className="hidden sm:inline-flex items-center gap-0.5 rounded border border-[var(--color-border)] px-1 py-0.5 text-[9px] font-medium text-[var(--color-text-disabled)]"
          aria-hidden="true"
        >
          ⌘K
        </kbd>
      </button>

      {/* Theme switcher */}
      <div className="relative">
        <button
          ref={themeButtonRef}
          onClick={() => setThemeMenuOpen((o) => !o)}
          className={cn(
            "flex items-center justify-center h-8 w-8 rounded-[var(--radius-md)]",
            "text-[var(--color-text-tertiary)] hover:text-[var(--color-text-primary)]",
            "hover:bg-[var(--color-surface-2)] transition-colors"
          )}
          aria-label="Switch theme"
          aria-expanded={themeMenuOpen}
          aria-haspopup="menu"
        >
          <ThemeIcon size={15} aria-hidden="true" />
        </button>
        <AnimatePresence>
          {themeMenuOpen && (
            <>
              <div
                className="fixed inset-0 z-10"
                onClick={() => setThemeMenuOpen(false)}
                aria-hidden="true"
              />
              <motion.div
                {...menuMotion}
                className="absolute right-0 top-full z-20 mt-1.5 w-36 rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-2)] shadow-[var(--shadow-panel)] p-1"
                role="menu"
                aria-label="Theme options"
              >
                {THEME_OPTIONS.map((opt) => {
                  const Icon = opt.icon;
                  return (
                    <button
                      key={opt.value}
                      role="menuitemradio"
                      aria-checked={theme === opt.value}
                      onClick={() => {
                        setTheme(opt.value);
                        setThemeMenuOpen(false);
                        themeButtonRef.current?.focus();
                      }}
                      className={cn(
                        "flex w-full items-center gap-2 rounded-[var(--radius-sm)] px-2.5 py-1.5 text-xs transition-colors",
                        theme === opt.value
                          ? "bg-[var(--color-brand-500)]/10 text-[var(--color-brand-300)]"
                          : "text-[var(--color-text-secondary)] hover:bg-[var(--color-surface-3)] hover:text-[var(--color-text-primary)]"
                      )}
                    >
                      <Icon size={13} aria-hidden="true" />
                      {opt.label}
                    </button>
                  );
                })}
              </motion.div>
            </>
          )}
        </AnimatePresence>
      </div>

      {/* Notifications */}
      <div className="relative">
        <button
          ref={notifButtonRef}
          onClick={() => setNotificationsPanelOpen(!notificationsPanelOpen)}
          className={cn(
            "relative flex items-center justify-center h-8 w-8 rounded-[var(--radius-md)]",
            "text-[var(--color-text-tertiary)] hover:text-[var(--color-text-primary)]",
            "hover:bg-[var(--color-surface-2)] transition-colors",
            notificationsPanelOpen && "bg-[var(--color-surface-2)]"
          )}
          aria-label={`Notifications, ${unread} unread`}
          aria-expanded={notificationsPanelOpen}
          aria-haspopup="dialog"
        >
          <Bell size={15} aria-hidden="true" />
          {unread > 0 && (
            <span
              className="absolute top-1 right-1 h-1.5 w-1.5 rounded-full bg-[var(--color-brand-400)]"
              aria-hidden="true"
            />
          )}
        </button>
      </div>

      {/* User menu */}
      <div className="relative">
        <button
          ref={userButtonRef}
          onClick={() => setUserMenuOpen((o) => !o)}
          className={cn(
            "flex items-center gap-2 h-8 rounded-[var(--radius-md)] px-2",
            "text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)]",
            "hover:bg-[var(--color-surface-2)] transition-colors"
          )}
          aria-label={`User menu for ${CURRENT_USER.name}`}
          aria-expanded={userMenuOpen}
          aria-haspopup="menu"
        >
          <Avatar name={CURRENT_USER.name} size="sm" />
          <ChevronDown size={12} className="text-[var(--color-text-tertiary)]" aria-hidden="true" />
        </button>
        <AnimatePresence>
          {userMenuOpen && (
            <>
              <div
                className="fixed inset-0 z-10"
                onClick={() => setUserMenuOpen(false)}
                aria-hidden="true"
              />
              <motion.div
                {...menuMotion}
                className="absolute right-0 top-full z-20 mt-1.5 w-56 rounded-[var(--radius-lg)] border border-[var(--color-border)] bg-[var(--color-surface-2)] shadow-[var(--shadow-panel)] p-1"
                role="menu"
                aria-label="User menu"
              >
                <div className="px-3 py-2.5 border-b border-[var(--color-border-subtle)]">
                  <p className="text-xs font-semibold text-[var(--color-text-primary)]">
                    {CURRENT_USER.name}
                  </p>
                  <p className="text-[11px] text-[var(--color-text-tertiary)] mt-0.5">
                    {CURRENT_USER.role}
                  </p>
                </div>
                {[
                  { label: "Profile", href: "#" },
                  { label: "Preferences", href: "/settings" },
                  { label: "Keyboard shortcuts", href: "#" },
                ].map((item) => (
                  <button
                    key={item.label}
                    role="menuitem"
                    className="flex w-full items-center gap-2 rounded-[var(--radius-sm)] px-3 py-1.5 text-xs text-[var(--color-text-secondary)] hover:bg-[var(--color-surface-3)] hover:text-[var(--color-text-primary)] transition-colors"
                    onClick={() => setUserMenuOpen(false)}
                  >
                    {item.label}
                  </button>
                ))}
                <div className="border-t border-[var(--color-border-subtle)] mt-1 pt-1">
                  <button
                    role="menuitem"
                    className="flex w-full items-center gap-2 rounded-[var(--radius-sm)] px-3 py-1.5 text-xs text-[var(--color-error)] hover:bg-[var(--color-error)]/10 transition-colors"
                    onClick={() => setUserMenuOpen(false)}
                  >
                    Sign out
                  </button>
                </div>
              </motion.div>
            </>
          )}
        </AnimatePresence>
      </div>
    </header>
  );
}
