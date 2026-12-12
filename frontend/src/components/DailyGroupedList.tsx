import { PeriodSummary, Transaction } from "../api/expenses";
import { formatINR } from "../utils/currency";

interface DailyGroupedListProps {
  transactions: Transaction[];
  dailyTotals: PeriodSummary[];
  onEdit: (tx: Transaction) => void;
  onDelete: (tx: Transaction) => void;
  onClearFilters: () => void;
  hasActiveFilters: boolean;
}

const CREDIT_WAYS = new Set(["ICICI Credit Card", "Amazon Pay Later"]);

export default function DailyGroupedList({
  transactions,
  dailyTotals,
  onEdit,
  onDelete,
  onClearFilters,
  hasActiveFilters,
}: DailyGroupedListProps) {
  if (transactions.length === 0) {
    return (
      <div className="rounded-xl bg-white border border-slate-200 p-10 text-center shadow-sm">
        <p className="text-sm font-medium text-slate-700">
          No matching entries found.
        </p>
        {hasActiveFilters ? (
          <button
            type="button"
            onClick={onClearFilters}
            className="mt-3 rounded-lg bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100"
          >
            Clear Filters
          </button>
        ) : (
          <p className="mt-1 text-xs text-slate-500">
            Click &quot;+ Add Entry&quot; to log your first expense or inflow.
          </p>
        )}
      </div>
    );
  }

  const dailyMap = new Map<string, PeriodSummary>();
  dailyTotals.forEach((d) => {
    if (d.date) dailyMap.set(d.date, d);
  });

  const groups = new Map<string, Transaction[]>();
  transactions.forEach((tx) => {
    const existing = groups.get(tx.transaction_date) || [];
    existing.push(tx);
    groups.set(tx.transaction_date, existing);
  });

  return (
    <div className="space-y-4">
      {Array.from(groups.entries()).map(([dateStr, items]) => {
        const daySummary = dailyMap.get(dateStr);
        return (
          <div
            key={dateStr}
            className="rounded-xl bg-white border border-slate-200 shadow-sm overflow-hidden"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-50 border-b border-slate-200 px-4 py-2.5">
              <span className="text-sm font-semibold text-slate-800">
                {dateStr}
              </span>
              {daySummary && (
                <div className="flex items-center gap-3 text-xs">
                  {Number(daySummary.inflows) > 0 && (
                    <span className="font-medium text-emerald-600">
                      In: {formatINR(daySummary.inflows)}
                    </span>
                  )}
                  <span className="font-medium text-rose-600">
                    Out: {formatINR(daySummary.outflows)}
                  </span>
                  <span className="font-semibold text-slate-900">
                    Day Net: {formatINR(daySummary.net)}
                  </span>
                </div>
              )}
            </div>

            <ul className="divide-y divide-slate-100">
              {items.map((tx) => {
                const isIncome = tx.entry_type === "income";
                const isCredit = CREDIT_WAYS.has(tx.payment_way);
                return (
                  <li
                    key={tx.id}
                    className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 px-4 py-3 hover:bg-slate-50/70"
                  >
                    <div className="space-y-0.5">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-sm font-medium text-slate-900">
                          {tx.category_name}
                        </span>
                        <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-700">
                          {tx.payment_way}
                        </span>
                        {isIncome && (
                          <span className="rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700">
                            Inflow
                          </span>
                        )}
                        {isCredit && (
                          <span className="rounded-full bg-amber-50 px-2 py-0.5 text-xs font-medium text-amber-700">
                            Credit
                          </span>
                        )}
                      </div>
                      {tx.notes && (
                        <p className="text-xs text-slate-500">{tx.notes}</p>
                      )}
                    </div>

                    <div className="flex items-center justify-between sm:justify-end gap-4">
                      <span
                        className={`text-sm font-semibold ${
                          isIncome ? "text-emerald-600" : "text-slate-900"
                        }`}
                      >
                        {isIncome ? "+" : "-"}
                        {formatINR(tx.amount)}
                      </span>
                      <div className="flex items-center gap-2 text-xs">
                        <button
                          type="button"
                          onClick={() => onEdit(tx)}
                          className="font-medium text-indigo-600 hover:underline"
                        >
                          Edit
                        </button>
                        <button
                          type="button"
                          onClick={() => onDelete(tx)}
                          className="font-medium text-rose-600 hover:underline"
                        >
                          Delete
                        </button>
                      </div>
                    </div>
                  </li>
                );
              })}
            </ul>
          </div>
        );
      })}
    </div>
  );
}
