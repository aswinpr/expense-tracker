import { KpiSummary } from "../../api/expenses";
import { formatINR } from "../../utils/currency";

interface KpiInsightCardsProps {
  kpi: KpiSummary;
}

export default function KpiInsightCards({ kpi }: KpiInsightCardsProps) {
  const netPositive = Number(kpi.net_savings) >= 0;

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
      <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
          Average Daily Spend
        </p>
        <p className="mt-1 text-xl font-bold text-slate-900">
          {formatINR(kpi.average_daily_spend)}
        </p>
        <p className="mt-1 text-xs text-slate-400">Outflows per day</p>
      </div>

      <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
          Highest Spending Day
        </p>
        <p className="mt-1 text-xl font-bold text-rose-600">
          {kpi.highest_spending_day
            ? formatINR(kpi.highest_spending_day.amount)
            : "—"}
        </p>
        <p className="mt-1 text-xs text-slate-400">
          {kpi.highest_spending_day ? kpi.highest_spending_day.date : "No outflows"}
        </p>
      </div>

      <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
          Top Category
        </p>
        <p className="mt-1 text-xl font-bold text-indigo-600 truncate">
          {kpi.top_category ? kpi.top_category.name : "—"}
        </p>
        <p className="mt-1 text-xs text-slate-400">
          {kpi.top_category ? formatINR(kpi.top_category.amount) : "No outflows"}
        </p>
      </div>

      <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
          Most Used Payment Way
        </p>
        <p className="mt-1 text-xl font-bold text-slate-900 truncate">
          {kpi.most_used_payment_way
            ? kpi.most_used_payment_way.payment_way
            : "—"}
        </p>
        <p className="mt-1 text-xs text-slate-400">
          {kpi.most_used_payment_way
            ? `${kpi.most_used_payment_way.count} tx · ${formatINR(
                kpi.most_used_payment_way.amount
              )}`
            : "No transactions"}
        </p>
      </div>

      <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
          Net Savings
        </p>
        <p
          className={`mt-1 text-xl font-bold ${
            netPositive ? "text-emerald-600" : "text-rose-600"
          }`}
        >
          {formatINR(kpi.net_savings)}
        </p>
        <p className="mt-1 text-xs text-slate-400">
          In {formatINR(kpi.total_inflows)} · Out {formatINR(kpi.total_outflows)}
        </p>
      </div>
    </div>
  );
}
