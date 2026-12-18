import { formatINR } from "../../utils/currency";

export default function AccountsQuickStrip({ accounts = [], onEditBalanceOrLimit, onPayBill, onOpenBulkTag, onOpenRules, onQuickTransfer, onQuickSplit, }) {
    return (<div className="space-y-4">
      <div className="rounded-2xl bg-white dark:bg-[#111315] border border-[#E5E7EB] dark:border-[#1F2429] p-4 shadow-sm flex flex-wrap items-center justify-between gap-3">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-zinc-400">
          Quick Actions
        </span>
        <div className="flex flex-wrap items-center gap-2">
          <button type="button" onClick={onOpenBulkTag} className="rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] bg-[#F8FAFC] dark:bg-[#0B0D0E] px-3 py-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-200 hover:border-[#16A34A] hover:text-[#16A34A]">
            Bulk Tag
          </button>
          <button type="button" onClick={onOpenRules} className="rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] bg-[#F8FAFC] dark:bg-[#0B0D0E] px-3 py-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-200 hover:border-[#16A34A] hover:text-[#16A34A]">
            Auto-Tag Rule
          </button>
          <button type="button" onClick={onQuickTransfer} className="rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] bg-[#F8FAFC] dark:bg-[#0B0D0E] px-3 py-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-200 hover:border-[#16A34A] hover:text-[#16A34A]">
            Transfer Funds
          </button>
          <button type="button" onClick={onQuickSplit} className="rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] bg-[#F8FAFC] dark:bg-[#0B0D0E] px-3 py-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-200 hover:border-[#16A34A] hover:text-[#16A34A]">
            Split Payment
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {accounts.map((acc) => {
            const isCredit = acc.is_credit;
            const hasLimit = acc.credit_limit !== null && acc.credit_limit !== undefined;
            const pct = acc.utilization_percent !== null ? Number(acc.utilization_percent) : 0;

            return (<div key={acc.id} className="rounded-2xl bg-white dark:bg-[#111315] border border-[#E5E7EB] dark:border-[#1F2429] p-4 shadow-sm flex flex-col justify-between space-y-2.5">
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-slate-900 dark:text-white">
                    {acc.name}
                  </p>
                  <p className="text-[11px] text-slate-400">
                    {isCredit
                ? "Credit / Pay Later"
                : acc.account_category === "cash"
                    ? "💵 Cash on Hand"
                    : "Liquid Account"}
                  </p>
                </div>
                <button type="button" onClick={() => onEditBalanceOrLimit(acc)} className="text-[11px] font-semibold text-[#16A34A] hover:underline shrink-0">
                  {isCredit ? (hasLimit ? "Limit" : "Set Limit") : "Balance"}
                </button>
              </div>

              {isCredit ? (<div className="space-y-1.5">
                  <div className="flex items-baseline justify-between">
                    <span className="text-base font-bold text-slate-900 dark:text-white tabular-nums">
                      {hasLimit ? formatINR(acc.available_credit) : formatINR(acc.used_amount)}
                    </span>
                    <span className="text-[11px] text-slate-500 tabular-nums">
                      {hasLimit ? `Used ${formatINR(acc.used_amount)}` : "Used"}
                    </span>
                  </div>
                  {hasLimit && (<div className="h-1.5 w-full rounded-full bg-slate-100 dark:bg-zinc-800 overflow-hidden">
                      <div className={`h-full ${pct >= 80 ? "bg-rose-500" : pct >= 50 ? "bg-amber-500" : "bg-[#16A34A]"}`} style={{ width: `${Math.min(100, Math.max(0, pct))}%` }}/>
                    </div>)}
                  <div className="flex justify-end">
                    <button type="button" onClick={() => onPayBill(acc)} className="text-[11px] font-semibold text-amber-700 hover:underline">
                      Pay Bill →
                    </button>
                  </div>
                </div>) : (<p className={`text-lg font-bold tabular-nums ${Number(acc.current_balance) >= 0 ? "text-slate-900 dark:text-white" : "text-rose-600"}`}>
                  {formatINR(acc.current_balance)}
                </p>)}
            </div>);
        })}
      </div>
    </div>);
}
