import { test, expect } from "vitest";
import { agreement, fmt } from "./format";
test("missing and small values", () => {
  expect(fmt(null)).toBe("—");
  expect(fmt(1e-7)).toBe("1.00e-7");
});
test("independent classifications", () => {
  expect(
    agreement({
      continuum: { label: "Alpha" },
      magnetogram: { label: "Beta" },
    }),
  ).toBe("Disagreement");
  expect(agreement({})).toMatch(/Awaiting/);
});
