"use client";

import { useEffect, useRef, useState, useCallback, useId } from "react";
import { motion, AnimatePresence, useReducedMotion } from "framer-motion";
import { useRouter } from "next/navigation";
import { Search, ArrowRight, FlaskConical, FileText, BookOpen, ShieldCheck, Database, BarChart2, Settings, LayoutDashboard, Lightbulb, FlaskRound, Plus } from "lucide-react";
import { useUiStore } from "@/lib/store/ui";
import { useKeyboard } from "@/lib/hooks/useKeyboard";
import { useResearchStore } from "@/lib/store/research";
import { cn } from "@/lib/utils";
import { MOCK_EXPERIMENTS } from "@/lib/mock/experiments";
import { MOCK_EVIDENCE } from "@/lib/mock/evidence";
import { MOCK_KNOWLEDGE } from "@/lib/mock/knowledge";
import { MOCK_HYPOTHESES } from "@/lib/mock/research";

interface CommandItem {
  id: string;
  label: string;
  description?: string;
  category: string;
  icon: React.ReactNode;
  action: () => void;
  keywords?: string[];
}

export function CommandPalette() {
  const { commandOpen, setCommandOpen } = useUiStore();
  const { startNewJourney } = useResearchStore();
  const router = useRouter();
  const inputRef = useRef<HTMLInputElement>(null);
  const listboxRef = useRef<HTMLDivElement>(null);
  const triggerRef = useRef<HTMLElement | null>(null);
  const [query, setQuery] = useState("");
  const [selectedIndex, setSelectedIndex] = useState(0);
  const shouldReduceMotion = useReducedMotion();
  const labelId = useId();
  const listboxId = useId();

  const close = useCallback(() => {
    setCommandOpen(false);
    setQuery("");
    setSelectedIndex(0);
    // Return focus to the element that opened the palette
    triggerRef.current?.focus?.();
    triggerRef.current = null;
  }, [setCommandOpen]);

  useKeyboard([
    {
      key: "k", meta: true, handler: () => {
        // Capture trigger before opening
        triggerRef.current = document.activeElement as HTMLElement;
        setCommandOpen(true);
      }
    },
    { key: "Escape", handler: () => { if (commandOpen) close(); } },
  ]);

  useEffect(() => {
    if (commandOpen) {
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  }, [commandOpen]);

  const navigate = (href: string) => {
    router.push(href);
    close();
  };

  const COMMANDS: CommandItem[] = [
    {
      id: "nav-dashboard",
      label: "Go to Dashboard",
      category: "Navigation",
      icon: <LayoutDashboard size={14} aria-hidden="true" />,
      action: () => navigate("/"),
      keywords: ["home", "overview"],
    },
    {
      id: "nav-experiments",
      label: "Go to Experiments",
      category: "Navigation",
      icon: <FlaskConical size={14} aria-hidden="true" />,
      action: () => navigate("/experiments"),
    },
    {
      id: "nav-evidence",
      label: "Go to Evidence",
      category: "Navigation",
      icon: <FileText size={14} aria-hidden="true" />,
      action: () => navigate("/evidence"),
    },
    {
      id: "nav-knowledge",
      label: "Go to Knowledge",
      category: "Navigation",
      icon: <BookOpen size={14} aria-hidden="true" />,
      action: () => navigate("/knowledge"),
    },
    {
      id: "nav-validation",
      label: "Go to Validation",
      category: "Navigation",
      icon: <ShieldCheck size={14} aria-hidden="true" />,
      action: () => navigate("/validation"),
    },
    {
      id: "nav-datasets",
      label: "Go to Datasets",
      category: "Navigation",
      icon: <Database size={14} aria-hidden="true" />,
      action: () => navigate("/datasets"),
    },
    {
      id: "nav-reports",
      label: "Go to Reports",
      category: "Navigation",
      icon: <BarChart2 size={14} aria-hidden="true" />,
      action: () => navigate("/reports"),
    },
    {
      id: "nav-settings",
      label: "Go to Settings",
      category: "Navigation",
      icon: <Settings size={14} aria-hidden="true" />,
      action: () => navigate("/settings"),
    },
    {
      id: "action-new-journey",
      label: "New Research Journey",
      description: "Start a new hypothesis-to-report research workflow",
      category: "Actions",
      icon: <Plus size={14} aria-hidden="true" />,
      action: () => { startNewJourney(); navigate("/research"); },
      keywords: ["hypothesis", "experiment", "create", "new"],
    },
    {
      id: "nav-research",
      label: "Go to Research Workspace",
      category: "Navigation",
      icon: <FlaskRound size={14} aria-hidden="true" />,
      action: () => navigate("/research"),
    },
    ...MOCK_HYPOTHESES.slice(0, 3).map((hyp) => ({
      id: `hyp-${hyp.id}`,
      label: hyp.id,
      description: hyp.title,
      category: "Hypotheses",
      icon: <Lightbulb size={14} aria-hidden="true" />,
      action: () => navigate(`/research`),
      keywords: hyp.tags,
    })),
    ...MOCK_EXPERIMENTS.slice(0, 6).map((exp) => ({
      id: `exp-${exp.id}`,
      label: exp.id,
      description: exp.title,
      category: "Experiments",
      icon: <FlaskConical size={14} aria-hidden="true" />,
      action: () => navigate(`/experiments`),
      keywords: exp.tags,
    })),
    ...MOCK_EVIDENCE.slice(0, 4).map((ev) => ({
      id: `ev-${ev.id}`,
      label: ev.id,
      description: ev.title,
      category: "Evidence",
      icon: <FileText size={14} aria-hidden="true" />,
      action: () => navigate(`/evidence`),
    })),
    ...MOCK_KNOWLEDGE.slice(0, 3).map((k) => ({
      id: `kn-${k.id}`,
      label: k.id,
      description: k.title,
      category: "Knowledge",
      icon: <BookOpen size={14} aria-hidden="true" />,
      action: () => navigate(`/knowledge`),
    })),
  ];

  const filtered = query.trim()
    ? COMMANDS.filter((c) => {
        const q = query.toLowerCase();
        return (
          c.label.toLowerCase().includes(q) ||
          c.description?.toLowerCase().includes(q) ||
          c.keywords?.some((kw) => kw.toLowerCase().includes(q)) ||
          c.category.toLowerCase().includes(q)
        );
      })
    : COMMANDS.filter((c) => c.category === "Navigation");

  useEffect(() => {
    setSelectedIndex(0);
  }, [query]);

  // Scroll selected item into view
  useEffect(() => {
    const list = listboxRef.current;
    if (!list) return;
    const selected = list.querySelector('[aria-selected="true"]') as HTMLElement;
    selected?.scrollIntoView({ block: "nearest" });
  }, [selectedIndex]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setSelectedIndex((i) => Math.min(i + 1, filtered.length - 1));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setSelectedIndex((i) => Math.max(i - 1, 0));
    } else if (e.key === "Enter" && filtered[selectedIndex]) {
      filtered[selectedIndex]!.action();
    }
  };

  // Group by category
  const groups: Record<string, CommandItem[]> = {};
  for (const item of filtered) {
    if (!groups[item.category]) groups[item.category] = [];
    groups[item.category]!.push(item);
  }

  const selectedItem = filtered[selectedIndex];

  return (
    <AnimatePresence>
      {commandOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: shouldReduceMotion ? 0 : 0.15 }}
            className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm"
            onClick={close}
            aria-hidden="true"
          />

          {/* Palette dialog */}
          <div
            className="fixed inset-0 z-50 flex items-start justify-center pt-[15vh] px-4"
            role="dialog"
            aria-modal="true"
            aria-labelledby={labelId}
          >
            <motion.div
              initial={{ opacity: 0, scale: shouldReduceMotion ? 1 : 0.97, y: shouldReduceMotion ? 0 : -12 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: shouldReduceMotion ? 1 : 0.97, y: shouldReduceMotion ? 0 : -12 }}
              transition={{ duration: shouldReduceMotion ? 0 : 0.18, ease: [0.4, 0, 0.2, 1] }}
              className="w-full max-w-lg overflow-hidden rounded-[var(--radius-xl)] border border-[var(--color-border)] bg-[var(--color-surface-1)] shadow-[var(--shadow-command)]"
            >
              {/* Search input */}
              <div className="flex items-center gap-3 px-4 py-3.5 border-b border-[var(--color-border-subtle)]">
                <Search size={15} className="text-[var(--color-text-tertiary)] shrink-0" aria-hidden="true" />
                <label id={labelId} className="sr-only">Command palette search</label>
                <input
                  ref={inputRef}
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Search or run a command…"
                  className="flex-1 bg-transparent text-sm text-[var(--color-text-primary)] placeholder:text-[var(--color-text-tertiary)] focus:outline-none"
                  aria-label="Command palette search"
                  aria-autocomplete="list"
                  aria-controls={listboxId}
                  aria-activedescendant={selectedItem ? `cmd-item-${selectedItem.id}` : undefined}
                  role="combobox"
                  aria-expanded="true"
                  autoComplete="off"
                  spellCheck={false}
                />
                <kbd
                  className="inline-flex items-center rounded border border-[var(--color-border)] px-1.5 py-0.5 text-[10px] text-[var(--color-text-disabled)]"
                  aria-hidden="true"
                >
                  Esc
                </kbd>
              </div>

              {/* Results */}
              <div
                ref={listboxRef}
                id={listboxId}
                className="max-h-[50vh] overflow-y-auto py-2"
                role="listbox"
                aria-label={`${filtered.length} command${filtered.length !== 1 ? "s" : ""} available`}
              >
                {filtered.length === 0 ? (
                  <div
                    className="py-10 text-center text-xs text-[var(--color-text-tertiary)]"
                    role="status"
                    aria-live="polite"
                  >
                    No results for "{query}"
                  </div>
                ) : (
                  Object.entries(groups).map(([category, items]) => (
                    <div key={category}>
                      <div className="px-4 py-1.5" role="presentation">
                        <span className="text-[10px] font-semibold uppercase tracking-widest text-[var(--color-text-disabled)]">
                          {category}
                        </span>
                      </div>
                      {items.map((item) => {
                        const globalIndex = filtered.indexOf(item);
                        const isSelected = globalIndex === selectedIndex;
                        return (
                          <div
                            key={item.id}
                            id={`cmd-item-${item.id}`}
                            role="option"
                            aria-selected={isSelected}
                            onClick={item.action}
                            onMouseEnter={() => setSelectedIndex(globalIndex)}
                            className={cn(
                              "flex w-full items-center gap-3 px-4 py-2.5 text-left transition-colors cursor-pointer",
                              isSelected
                                ? "bg-[var(--color-surface-2)]"
                                : "hover:bg-[var(--color-surface-2)]"
                            )}
                          >
                            <span className="text-[var(--color-text-tertiary)] shrink-0" aria-hidden="true">
                              {item.icon}
                            </span>
                            <div className="flex-1 min-w-0">
                              <p className="text-xs font-medium text-[var(--color-text-primary)] truncate">
                                {item.label}
                              </p>
                              {item.description && (
                                <p className="text-[11px] text-[var(--color-text-tertiary)] truncate mt-0.5">
                                  {item.description}
                                </p>
                              )}
                            </div>
                            {isSelected && (
                              <ArrowRight size={12} className="text-[var(--color-text-tertiary)] shrink-0" aria-hidden="true" />
                            )}
                          </div>
                        );
                      })}
                    </div>
                  ))
                )}
              </div>

              {/* Footer */}
              <div
                className="flex items-center gap-4 px-4 py-2.5 border-t border-[var(--color-border-subtle)] bg-[var(--color-surface-2)]"
                aria-hidden="true"
              >
                <span className="text-[10px] text-[var(--color-text-disabled)]">
                  <kbd className="font-mono">↑↓</kbd> navigate
                </span>
                <span className="text-[10px] text-[var(--color-text-disabled)]">
                  <kbd className="font-mono">↵</kbd> select
                </span>
                <span className="text-[10px] text-[var(--color-text-disabled)]">
                  <kbd className="font-mono">Esc</kbd> close
                </span>
              </div>
            </motion.div>
          </div>
        </>
      )}
    </AnimatePresence>
  );
}
