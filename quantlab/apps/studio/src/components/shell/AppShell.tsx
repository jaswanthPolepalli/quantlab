"use client";

import { useEffect } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { Sidebar } from "./Sidebar";
import { TopBar } from "./TopBar";
import { CommandPalette } from "./CommandPalette";
import { NotificationsPanel } from "./NotificationsPanel";
import { SkipNav } from "@/components/a11y/SkipNav";
import { RouteAnnouncer } from "@/components/a11y/RouteAnnouncer";
import { useTheme } from "@/lib/hooks/useTheme";
import { useUiStore } from "@/lib/store/ui";
import { notificationService } from "@/lib/mock/services";

interface AppShellProps {
  children: React.ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  useTheme(); // Apply theme class to document

  const { setNotifications } = useUiStore();
  const shouldReduceMotion = useReducedMotion();

  useEffect(() => {
    // Bootstrap notifications from mock API
    notificationService.getAll().then(setNotifications);
  }, [setNotifications]);

  return (
    <>
      {/* Skip navigation link – visible on keyboard focus only */}
      <SkipNav />

      {/* Screen-reader route change announcer */}
      <RouteAnnouncer />

      <div className="flex h-dvh overflow-hidden bg-[var(--color-surface-0)]">
        <Sidebar />
        <div className="flex flex-1 flex-col min-w-0 overflow-hidden">
          <TopBar />
          <main
            className="flex-1 overflow-auto"
            id="main-content"
            tabIndex={-1}
            /* Remove default focus ring on programmatic focus */
            style={{ outline: "none" }}
          >
            <motion.div
              initial={{ opacity: 0, y: shouldReduceMotion ? 0 : 6 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{
                duration: shouldReduceMotion ? 0 : 0.22,
                ease: [0.4, 0, 0.2, 1],
              }}
              className="h-full"
            >
              {children}
            </motion.div>
          </main>
        </div>

        <CommandPalette />
        <NotificationsPanel />
      </div>
    </>
  );
}
