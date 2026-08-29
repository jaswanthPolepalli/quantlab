"use client";

import { useEffect, useRef } from "react";
import { usePathname } from "next/navigation";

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

/**
 * RouteAnnouncer – announces page navigation to screen readers and moves
 * focus to <main id="main-content"> after each client-side route change.
 *
 * WCAG 2.2 SC 2.4.3 Focus Order, 3.2.3 Consistent Navigation
 */
export function RouteAnnouncer() {
  const pathname = usePathname();
  const announcerRef = useRef<HTMLDivElement>(null);
  const isFirstRender = useRef(true);

  useEffect(() => {
    // Skip announcing the initial render (page already has focus from browser)
    if (isFirstRender.current) {
      isFirstRender.current = false;
      return;
    }

    const title = getTitle(pathname);

    // Move focus to main content area
    const main = document.getElementById("main-content");
    if (main) {
      main.focus({ preventScroll: true });
    }

    // Announce route change via live region
    if (announcerRef.current) {
      // Clear then set to ensure re-announcement even for same title
      announcerRef.current.textContent = "";
      // Small delay to ensure DOM update before announcement
      const timer = setTimeout(() => {
        if (announcerRef.current) {
          announcerRef.current.textContent = `Navigated to ${title}`;
        }
      }, 100);
      return () => clearTimeout(timer);
    }
  }, [pathname]);

  return (
    <div
      ref={announcerRef}
      role="status"
      aria-live="polite"
      aria-atomic="true"
      className="sr-only"
    />
  );
}
