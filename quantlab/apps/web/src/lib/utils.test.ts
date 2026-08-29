import { describe, it, expect } from "vitest";
import { cn, formatPercent, formatNumber } from "./utils";

describe("cn()", () => {
  it("merges class names", () => {
    expect(cn("foo", "bar")).toBe("foo bar");
  });

  it("handles conditional classes", () => {
    expect(cn("foo", false && "bar", "baz")).toBe("foo baz");
  });

  it("deduplicates tailwind classes via tailwind-merge", () => {
    expect(cn("p-4", "p-8")).toBe("p-8");
  });

  it("handles undefined and null gracefully", () => {
    expect(cn(undefined, null, "foo")).toBe("foo");
  });
});

describe("formatPercent()", () => {
  it("formats a decimal as percentage", () => {
    expect(formatPercent(0.1234)).toBe("12.34%");
  });

  it("respects custom decimal places", () => {
    expect(formatPercent(0.5, 0)).toBe("50%");
  });

  it("handles zero", () => {
    expect(formatPercent(0)).toBe("0.00%");
  });
});

describe("formatNumber()", () => {
  it("formats with commas", () => {
    expect(formatNumber(1000000)).toBe("1,000,000.00");
  });

  it("respects decimal precision", () => {
    expect(formatNumber(3.14159, 3)).toBe("3.142");
  });
});
