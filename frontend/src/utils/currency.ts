const inrFormatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

/**
 * Formats a decimal string or number as Indian Rupees (₹), e.g. "1250.50" -> "₹1,250.50".
 */
export function formatINR(value: string | number): string {
  const num = typeof value === "string" ? Number(value) : value;
  if (Number.isNaN(num)) {
    return "₹0.00";
  }
  return inrFormatter.format(num);
}

/**
 * Validates that an input string is a positive decimal with at most 10 integer digits
 * and at most 2 decimal places (matching Decimal(12, 2) > 0).
 */
export function isValidPositiveDecimal(raw: string): boolean {
  const trimmed = raw.trim();
  if (!/^\d{1,10}(\.\d{1,2})?$/.test(trimmed)) {
    return false;
  }
  return Number(trimmed) > 0;
}

/**
 * Returns today's local calendar date as YYYY-MM-DD.
 */
export function getTodayISO(): string {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}
