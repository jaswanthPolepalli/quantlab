/**
 * Environment / Data Source Mode Tests
 */

import { describe, it, expect, afterEach } from "vitest";
import {
  getDataSourceMode,
  setDataSourceMode,
  resetDataSourceMode,
  isLiveBackend,
} from "@/lib/api/env";

afterEach(() => {
  resetDataSourceMode();
});

describe("getDataSourceMode", () => {
  it("returns MOCK after setDataSourceMode(MOCK)", () => {
    setDataSourceMode("MOCK");
    expect(getDataSourceMode()).toBe("MOCK");
  });

  it("returns BACKEND after setDataSourceMode(BACKEND)", () => {
    setDataSourceMode("BACKEND");
    expect(getDataSourceMode()).toBe("BACKEND");
  });

  it("returns AUTO after setDataSourceMode(AUTO)", () => {
    setDataSourceMode("AUTO");
    expect(getDataSourceMode()).toBe("AUTO");
  });

  it("is memoised – returns same value on repeated calls", () => {
    setDataSourceMode("MOCK");
    const a = getDataSourceMode();
    const b = getDataSourceMode();
    expect(a).toBe(b);
  });
});

describe("isLiveBackend", () => {
  it("returns false when mode is MOCK", () => {
    setDataSourceMode("MOCK");
    expect(isLiveBackend()).toBe(false);
  });

  it("returns true when mode is BACKEND", () => {
    setDataSourceMode("BACKEND");
    expect(isLiveBackend()).toBe(true);
  });

  it("returns false when mode is AUTO", () => {
    setDataSourceMode("AUTO");
    expect(isLiveBackend()).toBe(false);
  });
});

describe("resetDataSourceMode", () => {
  it("allows mode to be re-resolved after reset", () => {
    setDataSourceMode("BACKEND");
    resetDataSourceMode();
    setDataSourceMode("MOCK");
    expect(getDataSourceMode()).toBe("MOCK");
  });
});
