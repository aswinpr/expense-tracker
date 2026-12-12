import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { DailySeriesPoint } from "../../api/expenses";
import { formatINR } from "../../utils/currency";

interface DailySpendingChartProps {
  data: DailySeriesPoint[];
}

export default function DailySpendingChart({ data }: DailySpendingChartProps) {
  const chartData = data
    .filter((d) => Number(d.outflows) > 0)
    .map((d) => ({
      date: d.date,
      outflows: Number(d.outflows),
      outflowsRaw: d.outflows,
    }));

  return (
    <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
      <div className="mb-3">
        <h3 className="text-sm font-semibold text-slate-800">
          Daily Spending Trend
        </h3>
        <p className="text-xs text-slate-500">
          Day-by-day outflow totals in ₹
        </p>
      </div>

      {chartData.length === 0 ? (
        <div className="h-64 flex items-center justify-center text-xs text-slate-400">
          No daily outflow data for the selected filters.
        </div>
      ) : (
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 8, right: 12, left: 0, bottom: 8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="date" tick={{ fontSize: 11 }} />
              <YAxis
                tick={{ fontSize: 11 }}
                tickFormatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`}
              />
              <Tooltip
                formatter={(value) => [formatINR(Number(value ?? 0)), "Outflow"]}
              />
              <Bar dataKey="outflows" fill="#e11d48" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
