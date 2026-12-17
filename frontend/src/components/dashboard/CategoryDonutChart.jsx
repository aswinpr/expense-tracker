import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { formatINR } from "../../utils/currency";

const COLORS = [
    "#16A34A",
    "#0EA5E9",
    "#F59E0B",
    "#8B5CF6",
    "#EC4899",
    "#14B8A6",
    "#64748B",
];

export default function CategoryDonutChart({ categoryBreakdown = [] }) {
    const data = categoryBreakdown.slice(0, 7).map((item) => ({
        name: item.category_name,
        value: Number(item.amount) || 0,
        percentage: item.percentage,
    }));

    const total = data.reduce((acc, d) => acc + d.value, 0);

    return (<div className="rounded-2xl bg-white dark:bg-[#111315] border border-[#E5E7EB] dark:border-[#1F2429] p-5 shadow-sm flex flex-col justify-between">
      <div>
        <h3 className="text-sm font-bold text-slate-900 dark:text-white">
          Category Allocation
        </h3>
        <p className="text-xs text-slate-500 dark:text-zinc-400">
          Share of spending by category
        </p>
      </div>

      {data.length === 0 ? (<div className="h-64 flex items-center justify-center text-xs text-slate-400">
          No expense categories in this period.
        </div>) : (<div className="mt-2 space-y-3">
          <div className="relative h-48 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={54} outerRadius={78} paddingAngle={2}>
                  {data.map((entry, idx) => (<Cell key={entry.name} fill={COLORS[idx % COLORS.length]}/>))}
                </Pie>
                <Tooltip formatter={(val) => formatINR(val)} contentStyle={{ borderRadius: "12px", borderColor: "#E5E7EB", fontSize: "12px" }}/>
              </PieChart>
            </ResponsiveContainer>
            <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
              <span className="text-[10px] font-medium uppercase tracking-wider text-slate-400">
                Total
              </span>
              <span className="text-sm font-bold text-slate-900 dark:text-white tabular-nums">
                {formatINR(total)}
              </span>
            </div>
          </div>

          <ul className="space-y-1.5 text-xs">
            {data.map((item, idx) => (<li key={item.name} className="flex items-center justify-between gap-2">
                <span className="flex items-center gap-2 min-w-0">
                  <span className="h-2.5 w-2.5 rounded-full shrink-0" style={{ backgroundColor: COLORS[idx % COLORS.length] }}/>
                  <span className="truncate text-slate-700 dark:text-zinc-300">{item.name}</span>
                </span>
                <span className="font-semibold text-slate-900 dark:text-white tabular-nums shrink-0">
                  {item.percentage}%
                </span>
              </li>))}
          </ul>
        </div>)}
    </div>);
}
