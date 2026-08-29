import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import { formatDistanceToNow, format } from "date-fns";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatRelativeTime(dateString: string): string {
  return formatDistanceToNow(new Date(dateString), { addSuffix: true });
}

export function formatDate(dateString: string, fmt = "MMM d, yyyy"): string {
  return format(new Date(dateString), fmt);
}

export function formatDateTime(dateString: string): string {
  return format(new Date(dateString), "MMM d, yyyy HH:mm");
}

export function formatPercent(value: number, decimals = 1): string {
  return `${(value * 100).toFixed(decimals)}%`;
}

export function formatNumber(value: number, decimals = 2): string {
  return value.toFixed(decimals);
}

export function formatBytes(bytes: number): string {
  if (bytes >= 1e12) return `${(bytes / 1e12).toFixed(1)} TB`;
  if (bytes >= 1e9) return `${(bytes / 1e9).toFixed(1)} GB`;
  if (bytes >= 1e6) return `${(bytes / 1e6).toFixed(1)} MB`;
  return `${(bytes / 1e3).toFixed(1)} KB`;
}

export function formatRows(rows: number): string {
  if (rows >= 1e9) return `${(rows / 1e9).toFixed(1)}B`;
  if (rows >= 1e6) return `${(rows / 1e6).toFixed(1)}M`;
  if (rows >= 1e3) return `${(rows / 1e3).toFixed(1)}K`;
  return rows.toString();
}

export function capitalise(str: string): string {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

export function slugToTitle(slug: string): string {
  return slug
    .split(/[-_]/)
    .map((w) => capitalise(w))
    .join(" ");
}

export function formatMetric(key: string, value: number): string {
  switch (key) {
    case "returns":
    case "maxDrawdown":
    case "alpha":
    case "winRate":
      return `${(value * 100).toFixed(1)}%`;
    case "pValue":
      return value < 0.001 ? "<0.001" : value.toFixed(3);
    case "sampleSize":
      return value.toLocaleString();
    default:
      return value.toFixed(2);
  }
}
