import { Area, AreaChart, ResponsiveContainer } from "recharts";
import { formatINR } from "../../utils/currency";

export default function KpiSparklineCard({ title, value, subtitle, badgeText, badgeTone = "emerald", icon, sparkData = [], sparkColor = "#16A34A", }) {
    const safeSpark = sparkData.length >= 2
        ? sparkData
        : [{ v: 0 }, { v: Number(value) || 0 }];

    const badgeClasses = {
        emerald: "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-400 dark:border-emerald-800",
        amber: "bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800",
        rose: "bg-rose-50 text-rose-700 border-rose-200 dark:bg-rose-950/40 dark:text-rose-400 dark:border-rose-800",
        slate: "bg-slate-100 text-slate-700 border-slate-200 dark:bg-zinc-800 dark:text-zinc-300 dark:border-zinc-700",
    }[badgeTone] || "bg-slate-100 text-slate-700 border-slate-200";

    const gradId = `spark-${title.replace(/[^a-zA-Z0-9]/g, "")}`;

    return (<div className="rounded-2xl bg-white dark:bg-[#111315] border border-[#E5E7EB] dark:border-[#1F2429] shadow-sm overflow-hidden flex flex-col justify-between">
      <div className="p-4 pb-2 space-y-2">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-emerald-50 dark:bg-emerald-950/40 text-[#16A34A] dark:text-[#22C55E] text-sm">
              {icon}
            </span>
            <p className="text-xs font-medium text-slate-500 dark:text-zinc-400">
              {title}
            </p>
          </div>
          {badgeText && (<span className={`rounded-full border px-2 py-0.5 text-[10px] font-semibold tabular-nums ${badgeClasses}`}>
              {badgeText}
            </span>)}
        </div>

        <p className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white tabular-nums">
          {formatINR(value)}
        </p>

        {subtitle && (<p className="text-[11px] text-slate-500 dark:text-zinc-400 truncate tabular-nums">
            {subtitle}
          </p>)}
      </div>

      <div className="h-11 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={safeSpark} margin={{ top: 4, right: 0, left: 0, bottom: 0 }}>
            <defs>
              <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={sparkColor} stopOpacity={0.22}/>
                <stop offset="95%" stopColor={sparkColor} stopOpacity={0.0}/>
              </linearGradient>
            </defs>
            <Area type="monotone" dataKey="v" stroke={sparkColor} strokeWidth={1.75} fill={`url(#${gradId})`} isAnimationActive={false}/>
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>);
}
