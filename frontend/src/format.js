export function fmt(v) {
  return v == null
    ? "—"
    : typeof v === "number"
      ? v && Math.abs(v) < 0.001
        ? v.toExponential(2)
        : +v.toFixed(2)
      : v;
}
export function agreement(r) {
  const a = r.continuum?.label,
    b = r.magnetogram?.label;
  return a && b
    ? a === b
      ? "Agreement"
      : "Disagreement"
    : "Awaiting both classifications";
}
