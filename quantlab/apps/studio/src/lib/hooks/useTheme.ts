"use client";

import { useEffect } from "react";
import { useUiStore } from "@/lib/store/ui";

export function useTheme() {
  const { theme, setTheme } = useUiStore();

  useEffect(() => {
    const root = document.documentElement;
    if (theme === "system") {
      const mq = window.matchMedia("(prefers-color-scheme: dark)");
      const apply = (dark: boolean) => {
        root.classList.toggle("dark", dark);
        root.classList.toggle("light", !dark);
      };
      apply(mq.matches);
      const handler = (e: MediaQueryListEvent) => apply(e.matches);
      mq.addEventListener("change", handler);
      return () => mq.removeEventListener("change", handler);
    } else {
      root.classList.toggle("dark", theme === "dark");
      root.classList.toggle("light", theme === "light");
    }
  }, [theme]);

  return { theme, setTheme };
}
