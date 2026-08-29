"use client";

import { useEffect } from "react";

type KeyHandler = (e: KeyboardEvent) => void;

interface KeyBinding {
  key: string;
  meta?: boolean;
  ctrl?: boolean;
  shift?: boolean;
  handler: KeyHandler;
}

export function useKeyboard(bindings: KeyBinding[]) {
  useEffect(() => {
    const handle = (e: KeyboardEvent) => {
      for (const binding of bindings) {
        const matchKey = e.key.toLowerCase() === binding.key.toLowerCase();
        const matchMeta = binding.meta ? e.metaKey || e.ctrlKey : true;
        const matchCtrl = binding.ctrl ? e.ctrlKey : true;
        const matchShift = binding.shift ? e.shiftKey : true;

        if (matchKey && matchMeta && matchCtrl && matchShift) {
          e.preventDefault();
          binding.handler(e);
          return;
        }
      }
    };

    window.addEventListener("keydown", handle);
    return () => window.removeEventListener("keydown", handle);
  }, [bindings]);
}
