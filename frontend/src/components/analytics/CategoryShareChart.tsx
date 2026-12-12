import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { CategoryBreakdownItem } from "../../api/expenses";
import { formatINR } from "../../utils/currency";

interface CategoryShareChartProps {
  data: CategoryBreakdownItem[];
}

const COLORS = [
  "#4f46e5",
  "#0ea5e9",
  "#10b981",
  "#f59e0b",
  "#ef4444",
  "#8b5cf6",
  "#ec4899",
  "#14b8a6",
  "#f97316",
  "#64748b",
];

export default function CategoryShareChart({ data }: CategoryShareChartProps) {
  const chartData = data.map((c) => ({
    name: c.category_name,
    value: Number(c.amount),
    percentage: c.percentage,
    rawAmount: c.amount,
  }));

  return (
    <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
      <div className="mb-3">
        <h3 className="text-sm font-semibold text-slate-800">
          Spending by &quot;For What&quot; Category
        </h3>
        <p className="text-xs text-slate-500">
          Outflow distribution and ranked share
        </p>
      </div>

      {chartData.length === 0 ? (
        <div className="h-64 flex items-center justify-center text-xs text-slate-400">
          No category spending for the selected filters.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 items-center">
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={chartData}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={52}
                  outerRadius={86}
                  paddingAngle={2}
                >
                  {chartData.map((entry, idx) => (
                    <Cell
                      key={entry.name}
                      fill={COLORS[idx % COLORS.length]}
                    />
                  ))}
                </Pie>
                <Tooltip
                  formatter={(value) => formatINR(Number(value ?? 0))}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>

          <ul className="space-y-2 max-h-64 overflow-y-auto pr-1">
            {data.map((item, idx) => (
              <li
                key={item.category_id}
                className="flex items-center justify-between text-xs border-b border-slate-100 pb-1.5"
              >
                <div className="flex items-center gap-2 min-w-0">
                  <span
                    className="h-2.5 w-2.5 rounded-full shrink-0"
                    style={{ backgroundColor: COLORS[idx % COLORS.length] }}
                  />
                  <span className="font-medium text-slate-800 truncate">
                    {item.category_name}
                  </span>
                </div>
                <div className="text-right shrink-0 ml-2">
                  <span className="font-semibold text-slate-900">
                    {formatINR(item.amount)}
                  </span>
                  <span className="ml-1.5 text-slate-500">
                    ({item.percentage}%)
                  </span>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
