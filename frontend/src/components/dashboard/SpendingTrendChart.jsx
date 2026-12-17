import { useMemo, useState } from "react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis, } from "recharts";
import { formatINR } from "../../utils/currency";

const TIMEFRAMES = ["1W", "1M", "3M", "1Y", "ALL"];

export default function SpendingTrendChart({ dailyTotals = [], monthlyTotals = [] }) {
    const [timeframe, setTimeframe] = useState("1M");

    const chartData = useMemo(() => {
        if (timeframe === "1Y" || timeframe === "ALL") {
            const sorted = [...monthlyTotals].sort((a, b) => a.year - b.year || a.month - b.month);
            const slice = timeframe === "1Y" ? sorted.slice(-12) : sorted;
            return slice.map((m) => ({
                label: `${String(m.month).padStart(2, "0")}/${String(m.year).slice(-2)}`,
                inflows: Number(m.inflows) || 0,
                outflows: Number(m.outflows) || 0,
            }));
        }
        const sortedDays = [...dailyTotals].sort((a, b) => a.date.localeCompare(b.date));
        const limit = timeframe === "1W" ? 7 : timeframe === "1M" ? 30 : 90;
        return sortedDays.slice(-limit).map((d) => ({
            label: d.date.slice(5),
            inflows: Number(d.inflows) || 0,
            outflows: Number(d.outflows) || 0,
        }));
    }, [timeframe, dailyTotals, monthlyTotals]);

    return (<div className="rounded-2xl bg-white dark:bg-[#111315] border border-[#E5E7EB] dark:border-[#1F2429] p-5 shadow-sm flex flex-col justify-between">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div>
          <h3 className="text-sm font-bold text-slate-900 dark:text-white">
            Spending &amp; Cashflow Trends
          </h3>
          <p className="text-xs text-slate-500 dark:text-zinc-400">
            Inflows vs. Outflows across selected window
          </p>
        </div>

        <div className="inline-flex rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] bg-[#F8FAFC] dark:bg-[#0B0D0E] p-0.5 text-xs">
          {TIMEFRAMES.map((tf) => (<button key={tf} type="button" onClick={() => setTimeframe(tf)} className={`rounded-lg px-2.5 py-1 font-semibold transition-colors ${timeframe === tf
                ? "bg-white dark:bg-[#1A1D21] text-[#16A34A] dark:text-[#22C55E] shadow-sm"
                : "text-slate-500 dark:text-zinc-400 hover:text-slate-900"}`}>
              {tf}
            </button>))}
        </div>
      </div>

      {chartData.length === 0 ? (<div className="h-64 flex items-center justify-center text-xs text-slate-400">
          No cashflow data for this period yet.
        </div>) : (<div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
              <defs>
                <linearGradient id="inflowGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#16A34A" stopOpacity={0.25}/>
                  <stop offset="95%" stopColor="#16A34A" stopOpacity={0}/>
                </linearGradient>
                <linearGradient id="outflowGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#E11D48" stopOpacity={0.2}/>
                  <stop offset="95%" stopColor="#E11D48" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#E5E7EB" vertical={false}/>
              <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#64748B" }} axisLine={false} tickLine={false}/>
              <YAxis tick={{ fontSize: 11, fill: "#64748B" }} axisLine={false} tickLine={false} width={56}/>
              <Tooltip formatter={(val) => formatINR(val)} contentStyle={{ borderRadius: "12px", borderColor: "#E5E7EB", fontSize: "12px" }}/>
              <Area type="monotone" dataKey="inflows" name="Inflows" stroke="#16A34A" strokeWidth={2} fill="url(#inflowGrad)"/>
              <Area type="monotone" dataKey="outflows" name="Outflows" stroke="#E11D48" strokeWidth={2} fill="url(#outflowGrad)"/>
            </AreaChart>
          </ResponsiveContainer>
        </div>)}
    </div>);
}
