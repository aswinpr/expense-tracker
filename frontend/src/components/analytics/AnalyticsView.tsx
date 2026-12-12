import { useCallback, useEffect, useState } from "react";
import {
  AnalyticsResponse,
  Category,
  fetchAnalytics,
  TransactionFilters,
} from "../../api/expenses";
import FilterBar from "../FilterBar";
import CategoryShareChart from "./CategoryShareChart";
import DailySpendingChart from "./DailySpendingChart";
import KpiInsightCards from "./KpiInsightCards";
import MonthlyCashFlowChart from "./MonthlyCashFlowChart";
import PaymentWayChart from "./PaymentWayChart";

interface AnalyticsViewProps {
  categories: Category[];
  availableYears: number[];
}

function getDefaultMonthFilters(): TransactionFilters {
  const now = new Date();
  return {
    year: String(now.getFullYear()),
    month: String(now.getMonth() + 1),
  };
}

export default function AnalyticsView({
  categories,
  availableYears,
}: AnalyticsViewProps) {
  const [filters, setFilters] = useState<TransactionFilters>(
    getDefaultMonthFilters
  );
  const [data, setData] = useState<AnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadAnalytics = useCallback(async () => {
    setError(null);
    if (
      filters.start_date &&
      filters.end_date &&
      filters.start_date > filters.end_date
    ) {
      setError("Start date cannot be after End date.");
      return;
    }
    setLoading(true);
    try {
      const res = await fetchAnalytics(filters);
      setData(res);
    } catch {
      setError("Failed to load analytics data. Please try again.");
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  const now = new Date();
  const currentYear = String(now.getFullYear());
  const currentMonth = String(now.getMonth() + 1);

  const isCurrentMonthScope =
    filters.year === currentYear &&
    filters.month === currentMonth &&
    !filters.date &&
    !filters.start_date &&
    !filters.end_date;

  const isFullYearScope =
    Boolean(filters.year) &&
    !filters.month &&
    !filters.date &&
    !filters.start_date &&
    !filters.end_date;

  const isMultiYearScope =
    !filters.year &&
    !filters.month &&
    !filters.date &&
    !filters.start_date &&
    !filters.end_date;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-white border border-slate-200 p-4 shadow-sm">
        <div>
          <h2 className="text-sm font-semibold text-slate-800">
            Analytics Scope
          </h2>
          <p className="text-xs text-slate-500">
            Quickly switch between current month, full year, or multi-year comparison
          </p>
        </div>
        <div className="inline-flex rounded-lg border border-slate-200 p-0.5 text-xs">
          <button
            type="button"
            onClick={() =>
              setFilters((prev) => ({
                ...prev,
                year: currentYear,
                month: currentMonth,
                date: "",
                start_date: "",
                end_date: "",
              }))
            }
            className={`rounded-md px-3 py-1.5 font-medium ${
              isCurrentMonthScope
                ? "bg-indigo-600 text-white"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Current Month
          </button>
          <button
            type="button"
            onClick={() =>
              setFilters((prev) => ({
                ...prev,
                year: prev.year || currentYear,
                month: "",
                date: "",
                start_date: "",
                end_date: "",
              }))
            }
            className={`rounded-md px-3 py-1.5 font-medium ${
              isFullYearScope
                ? "bg-indigo-600 text-white"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Full Year
          </button>
          <button
            type="button"
            onClick={() =>
              setFilters((prev) => ({
                ...prev,
                year: "",
                month: "",
                date: "",
                start_date: "",
                end_date: "",
              }))
            }
            className={`rounded-md px-3 py-1.5 font-medium ${
              isMultiYearScope
                ? "bg-indigo-600 text-white"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Multi-Year
          </button>
        </div>
      </div>

      <FilterBar
        filters={filters}
        categories={categories}
        availableYears={availableYears}
        onChange={setFilters}
        onClear={() => setFilters(getDefaultMonthFilters())}
      />

      {error && (
        <div className="rounded-lg bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="rounded-xl bg-white border border-slate-200 p-8 text-center text-sm text-slate-500">
          Loading analytics...
        </div>
      ) : data ? (
        <>
          <KpiInsightCards kpi={data.kpi_summary} />

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <DailySpendingChart data={data.daily_series} />
            <MonthlyCashFlowChart data={data.monthly_series} />
            <CategoryShareChart data={data.category_breakdown} />
            <PaymentWayChart
              data={data.payment_way_breakdown}
              creditUsage={data.kpi_summary.credit_usage}
            />
          </div>
        </>
      ) : null}
    </div>
  );
}
