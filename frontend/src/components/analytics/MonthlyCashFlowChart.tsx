import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { MonthlySeriesPoint } from "../../api/expenses";
import { formatINR } from "../../utils/currency";

interface MonthlyCashFlowChartProps {
  data: MonthlySeriesPoint[];
}

export default function MonthlyCashFlowChart({ data }: MonthlyCashFlowChartProps) {
  const chartData = data.map((m) => ({
    label: m.label,
    expenses: Number(m.expenses),
    inflows: Number(m.inflows),
  }));

  const hasAny = chartData.some((d) => d.expenses > 0 || d.inflows > 0);

  return (
    <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
      <div className="mb-3">
        <h3 className="text-sm font-semibold text-slate-800">
          Monthly Cash Flow Comparison
        </h3>
        <p className="text-xs text-slate-500">
          Expenses vs. Inflows (Salary &amp; Send by Brother)
        </p>
      </div>

      {!hasAny ? (
        <div className="h-64 flex items-center justify-center text-xs text-slate-400">
          No cash flow data for the selected filters.
        </div>
      ) : (
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 8, right: 12, left: 0, bottom: 8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="label" tick={{ fontSize: 11 }} />
              <YAxis
                tick={{ fontSize: 11 }}
                tickFormatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`}
              />
              <Tooltip
                formatter={(value, name) => [
                  formatINR(Number(value ?? 0)),
                  name === "inflows" ? "Inflows" : "Expenses",
                ]}
              />
              <Legend />
              <Bar dataKey="inflows" name="Inflows" fill="#059669" radius={[4, 4, 0, 0]} />
              <Bar dataKey="expenses" name="Expenses" fill="#e11d48" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
