"use client";

import { useEffect, useRef } from "react";
import { motion, AnimatePresence, useReducedMotion } from "framer-motion";
import { X, Bell, CheckCheck, Info, CheckCircle, AlertTriangle, XCircle } from "lucide-react";
import { useUiStore } from "@/lib/store/ui";
import { formatRelativeTime } from "@/lib/utils";
import { cn } from "@/lib/utils";
import type { Notification } from "@/types";

const SEVERITY_CONFIG = {
  info: { icon: Info, color: "text-[var(--color-info)]", bg: "bg-[var(--color-info)]/10", label: "Info" },
  success: { icon: CheckCircle, color: "text-[var(--color-success)]", bg: "bg-[var(--color-success)]/10", label: "Success" },
  warning: { icon: AlertTriangle, color: "text-[var(--color-warning)]", bg: "bg-[var(--color-warning)]/10", label: "Warning" },
  error: { icon: XCircle, color: "text-[var(--color-error)]", bg: "bg-[var(--color-error)]/10", label: "Error" },
};

function NotificationItem({
  notification,
  onMarkRead,
}: {
  notification: Notification;
  onMarkRead: (id: string) => void;
}) {
  const config = SEVERITY_CONFIG[notification.severity];
  const Icon = config.icon;

  return (
    <article
      aria-label={`${config.label}: ${notification.title}`}
      className={cn(
        "flex gap-3 px-4 py-3 transition-colors",
        !notification.read
          ? "bg-[var(--color-brand-500)]/5 hover:bg-[var(--color-surface-2)]"
          : "hover:bg-[var(--color-surface-2)]"
      )}
    >
      <div
        className={cn(
          "h-7 w-7 rounded-full flex items-center justify-center shrink-0 mt-0.5",
          config.bg
        )}
        aria-hidden="true"
      >
        <Icon size={13} className={config.color} aria-hidden="true" />
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2">
          <p
            className={cn(
              "text-xs font-medium leading-snug",
              notification.read
                ? "text-[var(--color-text-secondary)]"
                : "text-[var(--color-text-primary)]"
            )}
          >
            {notification.read ? null : (
              <span className="sr-only">(Unread) </span>
            )}
            {notification.title}
          </p>
          {!notification.read && (
            <button
              onClick={() => onMarkRead(notification.id)}
              className="shrink-0 text-[var(--color-text-disabled)] hover:text-[var(--color-text-tertiary)] transition-colors"
              aria-label={`Mark "${notification.title}" as read`}
            >
              <X size={11} aria-hidden="true" />
            </button>
          )}
        </div>
        <p className="text-[11px] text-[var(--color-text-tertiary)] mt-0.5 leading-snug">
          {notification.message}
        </p>
        <p className="text-[10px] text-[var(--color-text-disabled)] mt-1">
          <time dateTime={notification.timestamp}>
            {formatRelativeTime(notification.timestamp)}
          </time>
        </p>
      </div>
    </article>
  );
}

export function NotificationsPanel() {
  const {
    notificationsPanelOpen,
    setNotificationsPanelOpen,
    notifications,
    markNotificationRead,
    markAllRead,
  } = useUiStore();

  const shouldReduceMotion = useReducedMotion();
  const panelRef = useRef<HTMLDivElement>(null);
  const closeButtonRef = useRef<HTMLButtonElement>(null);

  const unread = notifications.filter((n) => !n.read).length;

  // Focus the close button when panel opens
  useEffect(() => {
    if (notificationsPanelOpen) {
      setTimeout(() => closeButtonRef.current?.focus(), 50);
    }
  }, [notificationsPanelOpen]);

  // Trap focus + close on Escape
  useEffect(() => {
    if (!notificationsPanelOpen) return;
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setNotificationsPanelOpen(false);
      }
    };
    document.addEventListener("keydown", handler);
    return () => document.removeEventListener("keydown", handler);
  }, [notificationsPanelOpen, setNotificationsPanelOpen]);

  const panelMotion = {
    initial: { opacity: 0, x: shouldReduceMotion ? 0 : 16, scale: shouldReduceMotion ? 1 : 0.97 },
    animate: { opacity: 1, x: 0, scale: 1 },
    exit: { opacity: 0, x: shouldReduceMotion ? 0 : 16, scale: shouldReduceMotion ? 1 : 0.97 },
    transition: { duration: shouldReduceMotion ? 0 : 0.16, ease: [0.4, 0, 0.2, 1] },
  };

  return (
    <AnimatePresence>
      {notificationsPanelOpen && (
        <>
          <div
            className="fixed inset-0 z-30"
            onClick={() => setNotificationsPanelOpen(false)}
            aria-hidden="true"
          />
          <motion.div
            ref={panelRef}
            {...panelMotion}
            className={cn(
              "fixed right-4 top-[calc(var(--spacing-topbar)+8px)] z-40",
              "w-80 rounded-[var(--radius-xl)] border border-[var(--color-border)]",
              "bg-[var(--color-surface-1)] shadow-[var(--shadow-panel)] overflow-hidden"
            )}
            role="dialog"
            aria-modal="true"
            aria-label={`Notifications – ${unread} unread`}
          >
            {/* Header */}
            <div className="flex items-center justify-between px-4 py-3 border-b border-[var(--color-border-subtle)]">
              <div className="flex items-center gap-2">
                <Bell size={13} className="text-[var(--color-text-tertiary)]" aria-hidden="true" />
                <span className="text-xs font-semibold text-[var(--color-text-primary)]">
                  Notifications
                </span>
                {unread > 0 && (
                  <span
                    className="rounded-full bg-[var(--color-brand-500)] px-1.5 py-0.5 text-[10px] font-semibold text-white"
                    aria-label={`${unread} unread`}
                  >
                    {unread}
                  </span>
                )}
              </div>
              <div className="flex items-center gap-2">
                {unread > 0 && (
                  <button
                    onClick={markAllRead}
                    className="text-[10px] text-[var(--color-brand-400)] hover:text-[var(--color-brand-300)] flex items-center gap-1"
                    aria-label="Mark all notifications as read"
                  >
                    <CheckCheck size={11} aria-hidden="true" />
                    Mark all read
                  </button>
                )}
                <button
                  ref={closeButtonRef}
                  onClick={() => setNotificationsPanelOpen(false)}
                  className="text-[var(--color-text-tertiary)] hover:text-[var(--color-text-primary)]"
                  aria-label="Close notifications"
                >
                  <X size={13} aria-hidden="true" />
                </button>
              </div>
            </div>

            {/* Live region – announces new notifications to screen readers */}
            <div
              aria-live="polite"
              aria-relevant="additions"
              aria-atomic="false"
              className="sr-only"
            >
              {unread > 0 ? `${unread} unread notification${unread !== 1 ? "s" : ""}` : ""}
            </div>

            {/* Notification list */}
            <div
              className="max-h-[60vh] overflow-y-auto divide-y divide-[var(--color-border-subtle)]"
              role="list"
              aria-label="Notification items"
            >
              {notifications.length === 0 ? (
                <div
                  className="py-12 text-center text-xs text-[var(--color-text-tertiary)]"
                  role="listitem"
                >
                  No notifications
                </div>
              ) : (
                notifications.map((n) => (
                  <NotificationItem
                    key={n.id}
                    notification={n}
                    onMarkRead={markNotificationRead}
                  />
                ))
              )}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
