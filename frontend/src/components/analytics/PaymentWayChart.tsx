import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { PaymentWayBreakdownItem } from "../../api/expenses";
import { formatINR } from "../../utils/currency";

interface PaymentWayChartProps {
  data: PaymentWayBreakdownItem[];
  creditUsage: string;
}

export default function PaymentWayChart({
  data,
  creditUsage,
}: PaymentWayChartProps) {
  const chartData = data.map((w) => ({
    payment_way: w.payment_way,
    amount: Number(w.amount),
    count: w.count,
    is_credit: w.is_credit,
    is_inflow: w.is_inflow,
  }));

  return (
    <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-sm font-semibold text-slate-800">
            Totals by Payment Way
          </h3>
          <p className="text-xs text-slate-500">
            Amber = Credit / Pay Later · Emerald = Inflow
          </p>
        </div>
        <div className="rounded-lg bg-amber-50 border border-amber-200 px-3 py-1 text-xs font-medium text-amber-800">
          Credit Exposure: {formatINR(creditUsage)}
        </div>
      </div>

      {chartData.length === 0 ? (
        <div className="h-64 flex items-center justify-center text-xs text-slate-400">
          No payment way activity for the selected filters.
        </div>
      ) : (
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={chartData}
              layout="vertical"
              margin={{ top: 4, right: 16, left: 24, bottom: 4 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis
                type="number"
                tick={{ fontSize: 11 }}
                tickFormatter={(v) => `₹${Number(v).toLocaleString("en-IN")}`}
              />
              <YAxis
                type="category"
                dataKey="payment_way"
                width={130}
                tick={{ fontSize: 11 }}
              />
              <Tooltip
                formatter={(value) => [formatINR(Number(value ?? 0)), "Total"]}
              />
              <Bar dataKey="amount" radius={[0, 4, 4, 0]}>
                {chartData.map((entry) => (
                  <Cell
                    key={entry.payment_way}
                    fill={
                      entry.is_credit
                        ? "#d97706"
                        : entry.is_inflow
                        ? "#059669"
                        : "#4f46e5"
                    }
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
