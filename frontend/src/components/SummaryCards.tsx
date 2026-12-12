import { useState } from "react";
import { SummaryResponse } from "../api/expenses";
import { formatINR } from "../utils/currency";

interface SummaryCardsProps {
  summary: SummaryResponse | null;
}

const MONTH_NAMES = [
  "",
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec",
];

export default function SummaryCards({ summary }: SummaryCardsProps) {
  const [breakdownTab, setBreakdownTab] = useState<"monthly" | "yearly">("monthly");

  if (!summary) {
    return null;
  }

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
            Total Inflows
          </p>
          <p className="mt-1 text-2xl font-bold text-emerald-600">
            {formatINR(summary.total_inflows)}
          </p>
          <p className="mt-1 text-xs text-slate-400">Salary &amp; Send by Brother</p>
        </div>

        <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
            Total Outflows
          </p>
          <p className="mt-1 text-2xl font-bold text-rose-600">
            {formatINR(summary.total_outflows)}
          </p>
          <p className="mt-1 text-xs text-slate-400">All spending payment ways</p>
        </div>

        <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
            Net Balance
          </p>
          <p
            className={`mt-1 text-2xl font-bold ${
              Number(summary.net_balance) >= 0 ? "text-slate-900" : "text-rose-600"
            }`}
          >
            {formatINR(summary.net_balance)}
          </p>
          <p className="mt-1 text-xs text-slate-400">Inflows minus Outflows</p>
        </div>

        <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
            Credit Usage
          </p>
          <p className="mt-1 text-2xl font-bold text-amber-600">
            {formatINR(summary.credit_usage)}
          </p>
          <p className="mt-1 text-xs text-slate-400">
            ICICI Credit Card &amp; Amazon Pay Later
          </p>
        </div>
      </div>

      {(summary.monthly_totals.length > 0 || summary.yearly_totals.length > 0) && (
        <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-sm font-semibold text-slate-800">
              Period Breakdown
            </h3>
            <div className="inline-flex rounded-lg border border-slate-200 p-0.5 text-xs">
              <button
                type="button"
                onClick={() => setBreakdownTab("monthly")}
                className={`rounded-md px-3 py-1 font-medium ${
                  breakdownTab === "monthly"
                    ? "bg-indigo-600 text-white"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                Monthly
              </button>
              <button
                type="button"
                onClick={() => setBreakdownTab("yearly")}
                className={`rounded-md px-3 py-1 font-medium ${
                  breakdownTab === "yearly"
                    ? "bg-indigo-600 text-white"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                Yearly
              </button>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="min-w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-4 font-medium">Period</th>
                  <th className="py-2 pr-4 font-medium">Inflows</th>
                  <th className="py-2 pr-4 font-medium">Outflows</th>
                  <th className="py-2 pr-4 font-medium">Net</th>
                  <th className="py-2 pr-4 font-medium">Credit Usage</th>
                  <th className="py-2 font-medium">Entries</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {(breakdownTab === "monthly"
                  ? summary.monthly_totals
                  : summary.yearly_totals
                ).map((row) => (
                  <tr
                    key={
                      breakdownTab === "monthly"
                        ? `${row.year}-${row.month}`
                        : String(row.year)
                    }
                  >
                    <td className="py-2 pr-4 font-medium text-slate-800">
                      {breakdownTab === "monthly" && row.month
                        ? `${MONTH_NAMES[row.month]} ${row.year}`
                        : row.year}
                    </td>
                    <td className="py-2 pr-4 text-emerald-600">
                      {formatINR(row.inflows)}
                    </td>
                    <td className="py-2 pr-4 text-rose-600">
                      {formatINR(row.outflows)}
                    </td>
                    <td className="py-2 pr-4 font-medium text-slate-900">
                      {formatINR(row.net)}
                    </td>
                    <td className="py-2 pr-4 text-amber-600">
                      {formatINR(row.credit_usage)}
                    </td>
                    <td className="py-2 text-slate-500">{row.count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
