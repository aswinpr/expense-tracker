import { formatINR } from "../utils/currency";
const CREDIT_WAYS = new Set(["ICICI Credit Card", "Amazon Pay Later", "Flipkart Pay Later"]);
export default function DailyGroupedList({ transactions, dailyTotals, creditAccountNames, selectedIds = new Set(), selectAllMatching = false, filteredCount = 0, onToggleSelect, onToggleSelectAllOnPage, onToggleSelectAllMatching, onEdit, onDelete, onConvertToEmi, onClearFilters, hasActiveFilters, }) {
    const creditSet = creditAccountNames && creditAccountNames.size > 0 ? creditAccountNames : CREDIT_WAYS;
    const allOnPageSelected = transactions.length > 0 && transactions.every((tx) => selectedIds.has(tx.id));
    if (transactions.length === 0) {
        return (<div className="rounded-xl bg-white border border-slate-200 p-10 text-center shadow-sm">
        <p className="text-sm font-medium text-slate-700">
          No matching entries found.
        </p>
        {hasActiveFilters ? (<button type="button" onClick={onClearFilters} className="mt-3 rounded-lg bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100">
            Clear Filters
          </button>) : (<p className="mt-1 text-xs text-slate-500">
            Click &quot;+ Add Entry&quot; to log your first expense or inflow.
          </p>)}
      </div>);
    }
    const dailyMap = new Map();
    dailyTotals.forEach((d) => {
        if (d.date)
            dailyMap.set(d.date, d);
    });
    const groups = new Map();
    transactions.forEach((tx) => {
        const existing = groups.get(tx.transaction_date) || [];
        existing.push(tx);
        groups.set(tx.transaction_date, existing);
    });
    return (<div className="space-y-4">
      {onToggleSelectAllOnPage && (<div className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-white border border-slate-200 px-4 py-2.5 text-xs">
          <label className="flex items-center gap-2 font-medium text-slate-700 cursor-pointer">
            <input type="checkbox" checked={allOnPageSelected || selectAllMatching} onChange={onToggleSelectAllOnPage} className="rounded border-slate-300 text-indigo-600"/>
            <span>Select All on Page ({transactions.length})</span>
          </label>
          {hasActiveFilters && allOnPageSelected && filteredCount > transactions.length && onToggleSelectAllMatching && (<button type="button" onClick={onToggleSelectAllMatching} className="font-semibold text-indigo-600 hover:underline">
              {selectAllMatching
                ? `All ${filteredCount} matching entries selected (Click to undo)`
                : `Select All Matching Current Filter (${filteredCount} entries)`}
            </button>)}
        </div>)}
      {Array.from(groups.entries()).map(([dateStr, items]) => {
            const daySummary = dailyMap.get(dateStr);
            return (<div key={dateStr} className="rounded-2xl bg-white border border-[#E5E7EB] shadow-sm overflow-hidden">
            <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-50 border-b border-slate-200 px-4 py-2.5">
              <span className="text-sm font-semibold text-slate-800">
                {dateStr}
              </span>
              {daySummary && (<div className="flex items-center gap-3 text-xs">
                  {Number(daySummary.inflows) > 0 && (<span className="font-medium text-emerald-600">
                      In: {formatINR(daySummary.inflows)}
                    </span>)}
                  <span className="font-medium text-rose-600">
                    Out: {formatINR(daySummary.outflows)}
                  </span>
                  <span className="font-semibold text-slate-900">
                    Day Net: {formatINR(daySummary.net)}
                  </span>
                </div>)}
            </div>

            <ul className="divide-y divide-slate-100">
              {items.map((tx) => {
                    const isIncome = tx.entry_type === "income";
                    const isTransfer = tx.entry_type === "transfer";
                    const isCredit = creditSet.has(tx.payment_way);
                    return (<li key={tx.id} className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 px-4 py-3 hover:bg-slate-50/70">
                    <div className="flex items-start gap-2.5">
                      {onToggleSelect && (<input type="checkbox" checked={selectAllMatching || selectedIds.has(tx.id)} onChange={() => onToggleSelect(tx.id)} className="mt-1 rounded border-slate-300 text-indigo-600"/>)}
                      <div className="space-y-0.5">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="text-sm font-medium text-slate-900">
                            {tx.category_name}
                          </span>
                          {tx.merchant_tag && (<span className="rounded-full bg-teal-50 border border-teal-200 px-2 py-0.5 text-xs font-semibold text-teal-800">
                              {tx.merchant_tag}
                            </span>)}
                          <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-700">
                            {tx.payment_way}
                          </span>
                          {isIncome && (<span className="rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-700">
                              Inflow
                            </span>)}
                          {isTransfer && (<span className="rounded-full bg-sky-50 px-2 py-0.5 text-xs font-medium text-sky-700">
                              Transfer → {tx.destination_account_name}
                            </span>)}
                          {tx.splits?.length > 0 && (<span className="rounded-full bg-purple-50 px-2 py-0.5 text-xs font-medium text-purple-700">
                              Split ({tx.splits.length})
                            </span>)}
                          {isCredit && !isTransfer && (<span className="rounded-full bg-amber-50 px-2 py-0.5 text-xs font-medium text-amber-700">
                              Credit
                            </span>)}
                          {tx.emi_plan_id && (<span className="rounded-full bg-indigo-50 px-2 py-0.5 text-xs font-medium text-indigo-700">
                              EMI
                            </span>)}
                        </div>
                        {tx.notes && (<p className="text-xs text-slate-500">{tx.notes}</p>)}
                      </div>
                    </div>

                    <div className="flex items-center justify-between sm:justify-end gap-4">
                      <span className={`text-sm font-semibold tabular-nums ${isIncome ? "text-emerald-600" : isTransfer ? "text-sky-700" : "text-slate-900"}`}>
                        {isIncome ? "+" : isTransfer ? "⇄ " : "-"}
                        {formatINR(tx.amount)}
                      </span>
                      <div className="flex items-center gap-2 text-xs">
                        {isCredit && !isIncome && !tx.emi_plan_id && onConvertToEmi && (<button type="button" onClick={() => onConvertToEmi(tx)} className="font-medium text-amber-700 hover:underline">
                            Convert to EMI
                          </button>)}
                        <button type="button" onClick={() => onEdit(tx)} className="font-medium text-indigo-600 hover:underline">
                          Edit
                        </button>
                        <button type="button" onClick={() => onDelete(tx)} className="font-medium text-rose-600 hover:underline">
                          Delete
                        </button>
                      </div>
                    </div>
                  </li>);
                })}
            </ul>
          </div>);
        })}
    </div>);
}
