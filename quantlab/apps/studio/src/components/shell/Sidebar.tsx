"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion, AnimatePresence, useReducedMotion } from "framer-motion";
import {
  FlaskConical,
  FileText,
  BookOpen,
  ShieldCheck,
  Database,
  BarChart2,
  Settings,
  LayoutDashboard,
  FlaskRound,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useUiStore } from "@/lib/store/ui";

const NAV_ITEMS = [
  { id: "dashboard", label: "Dashboard", href: "/", icon: LayoutDashboard },
  { id: "research", label: "Research", href: "/research", icon: FlaskRound },
  { id: "experiments", label: "Experiments", href: "/experiments", icon: FlaskConical },
  { id: "evidence", label: "Evidence", href: "/evidence", icon: FileText },
  { id: "knowledge", label: "Knowledge", href: "/knowledge", icon: BookOpen },
  { id: "validation", label: "Validation", href: "/validation", icon: ShieldCheck },
  { id: "datasets", label: "Datasets", href: "/datasets", icon: Database },
  { id: "reports", label: "Reports", href: "/reports", icon: BarChart2 },
] as const;

const BOTTOM_ITEMS = [
  { id: "settings", label: "Settings", href: "/settings", icon: Settings },
] as const;

export function Sidebar() {
  const pathname = usePathname();
  const { sidebarCollapsed, toggleSidebarCollapsed } = useUiStore();
  const shouldReduceMotion = useReducedMotion();

  const isActive = (href: string) => {
    if (href === "/") return pathname === "/";
    return pathname.startsWith(href);
  };

  const motionDuration = shouldReduceMotion ? 0 : 0.22;
  const labelDuration = shouldReduceMotion ? 0 : 0.15;
  const labelItemDuration = shouldReduceMotion ? 0 : 0.12;

  return (
    <motion.aside
      animate={{ width: sidebarCollapsed ? 56 : 220 }}
      transition={{ duration: motionDuration, ease: [0.4, 0, 0.2, 1] }}
      className="relative flex h-full flex-col border-r border-[var(--color-border)] bg-[var(--color-surface-1)] overflow-hidden shrink-0"
      aria-label="Primary sidebar"
    >
      {/* Wordmark */}
      <div
        className={cn(
          "flex h-[var(--spacing-topbar)] items-center border-b border-[var(--color-border-subtle)]",
          sidebarCollapsed ? "justify-center px-0" : "px-4 gap-2.5"
        )}
      >
        <div
          className="h-6 w-6 rounded-[var(--radius-sm)] bg-[var(--color-brand-500)] flex items-center justify-center shrink-0"
          aria-hidden="true"
        >
          <span className="text-[10px] font-black text-white tracking-tighter" aria-hidden="true">QL</span>
        </div>
        <AnimatePresence>
          {!sidebarCollapsed && (
            <motion.span
              initial={{ opacity: 0, x: shouldReduceMotion ? 0 : -8 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: shouldReduceMotion ? 0 : -8 }}
              transition={{ duration: labelDuration }}
              className="text-sm font-bold text-[var(--color-text-primary)] tracking-tight whitespace-nowrap"
              aria-hidden="true"
            >
              QuantLab Studio
            </motion.span>
          )}
        </AnimatePresence>
      </div>

      {/* Main nav */}
      <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-0.5" aria-label="Main navigation">
        {NAV_ITEMS.map((item) => {
          const active = isActive(item.href);
          const Icon = item.icon;
          return (
            <Link
              key={item.id}
              href={item.href}
              className={cn(
                "group relative flex items-center rounded-[var(--radius-md)] text-sm transition-all duration-150",
                sidebarCollapsed ? "h-9 w-9 justify-center" : "h-9 px-2.5 gap-2.5",
                active
                  ? "bg-[var(--color-brand-500)]/10 text-[var(--color-brand-300)]"
                  : "text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)] hover:bg-[var(--color-surface-2)]"
              )}
              aria-label={sidebarCollapsed ? item.label : undefined}
              aria-current={active ? "page" : undefined}
            >
              {active && (
                <motion.div
                  layoutId="sidebar-active-pill"
                  className="absolute inset-0 rounded-[var(--radius-md)] bg-[var(--color-brand-500)]/10"
                  transition={{ duration: shouldReduceMotion ? 0 : 0.2, ease: [0.4, 0, 0.2, 1] }}
                />
              )}
              <Icon
                size={16}
                className={cn(
                  "shrink-0 z-10",
                  active && "text-[var(--color-brand-400)]"
                )}
                aria-hidden="true"
              />
              <AnimatePresence>
                {!sidebarCollapsed && (
                  <motion.span
                    initial={{ opacity: 0, x: shouldReduceMotion ? 0 : -4 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: shouldReduceMotion ? 0 : -4 }}
                    transition={{ duration: labelItemDuration }}
                    className="relative z-10 font-medium whitespace-nowrap"
                  >
                    {item.label}
                  </motion.span>
                )}
              </AnimatePresence>
            </Link>
          );
        })}
      </nav>

      {/* Bottom nav */}
      <div className="border-t border-[var(--color-border-subtle)] py-3 px-2 space-y-0.5">
        {BOTTOM_ITEMS.map((item) => {
          const active = isActive(item.href);
          const Icon = item.icon;
          return (
            <Link
              key={item.id}
              href={item.href}
              className={cn(
                "group flex items-center rounded-[var(--radius-md)] text-sm transition-all duration-150",
                sidebarCollapsed ? "h-9 w-9 justify-center" : "h-9 px-2.5 gap-2.5",
                active
                  ? "bg-[var(--color-brand-500)]/10 text-[var(--color-brand-300)]"
                  : "text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)] hover:bg-[var(--color-surface-2)]"
              )}
              aria-label={sidebarCollapsed ? item.label : undefined}
              aria-current={active ? "page" : undefined}
            >
              <Icon size={16} className="shrink-0" aria-hidden="true" />
              <AnimatePresence>
                {!sidebarCollapsed && (
                  <motion.span
                    initial={{ opacity: 0, x: shouldReduceMotion ? 0 : -4 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: shouldReduceMotion ? 0 : -4 }}
                    transition={{ duration: labelItemDuration }}
                    className="font-medium whitespace-nowrap"
                  >
                    {item.label}
                  </motion.span>
                )}
              </AnimatePresence>
            </Link>
          );
        })}
      </div>

      {/* Collapse toggle */}
      <button
        onClick={toggleSidebarCollapsed}
        className={cn(
          "absolute -right-3 top-[calc(var(--spacing-topbar)+24px)] z-20",
          "h-6 w-6 rounded-full border border-[var(--color-border)] bg-[var(--color-surface-2)]",
          "flex items-center justify-center",
          "text-[var(--color-text-tertiary)] hover:text-[var(--color-text-primary)]",
          "hover:bg-[var(--color-surface-3)] transition-colors"
        )}
        aria-label={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
        aria-expanded={!sidebarCollapsed}
      >
        {sidebarCollapsed
          ? <ChevronRight size={12} aria-hidden="true" />
          : <ChevronLeft size={12} aria-hidden="true" />}
      </button>
    </motion.aside>
  );
}
