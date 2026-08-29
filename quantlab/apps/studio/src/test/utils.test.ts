import { describe, it, expect } from "vitest";
import {
  formatPercent,
  formatNumber,
  formatBytes,
  formatRows,
  capitalise,
  slugToTitle,
  cn,
} from "@/lib/utils";

describe("formatPercent", () => {
  it("formats positive values", () => {
    expect(formatPercent(0.187)).toBe("18.7%");
  });
  it("formats negative values", () => {
    expect(formatPercent(-0.082)).toBe("-8.2%");
  });
  it("respects decimals param", () => {
    expect(formatPercent(0.1234, 2)).toBe("12.34%");
  });
});

describe("formatNumber", () => {
  it("formats to 2 decimals by default", () => {
    expect(formatNumber(1.4244)).toBe("1.42");
  });
});

describe("formatBytes", () => {
  it("formats GB", () => {
    expect(formatBytes(18_400_000_000)).toBe("18.4 GB");
  });
  it("formats MB", () => {
    expect(formatBytes(450_000_000)).toBe("450.0 MB");
  });
});

describe("formatRows", () => {
  it("formats billions", () => {
    expect(formatRows(1_200_000_000)).toBe("1.2B");
  });
  it("formats millions", () => {
    expect(formatRows(512_000_000)).toBe("512.0M");
  });
  it("formats thousands", () => {
    expect(formatRows(180_000)).toBe("180.0K");
  });
});

describe("capitalise", () => {
  it("capitalises first letter", () => {
    expect(capitalise("hello")).toBe("Hello");
  });
});

describe("slugToTitle", () => {
  it("converts hyphenated slug", () => {
    expect(slugToTitle("mean-reversion")).toBe("Mean Reversion");
  });
  it("converts underscored slug", () => {
    expect(slugToTitle("in_review")).toBe("In Review");
  });
});

describe("cn", () => {
  it("merges class names", () => {
    expect(cn("text-sm", "font-bold")).toBe("text-sm font-bold");
  });
  it("deduplicates conflicting tailwind classes", () => {
    expect(cn("p-2", "p-4")).toBe("p-4");
  });
});
