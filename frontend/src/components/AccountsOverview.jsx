import { formatINR } from "../utils/currency";

const CATEGORY_LABELS = {
    bank: "Bank Account",
    wallet: "Wallet",
    gift_card: "Gift Card",
    cash: "Cash",
    credit_card: "Credit Card",
    pay_later: "Pay Later",
};

function getUtilizationBarColor(pct) {
    if (pct >= 80)
        return "bg-rose-600";
    if (pct >= 50)
        return "bg-amber-500";
    return "bg-emerald-500";
}

export default function AccountsOverview({ accountsData, onEditBalanceOrLimit, onPayBill, onAddAccount, onReconcileCash, }) {
    if (!accountsData || !accountsData.accounts) {
        return null;
    }
    const { accounts, summary } = accountsData;
    const liquidAccounts = accounts.filter((a) => !a.is_credit);
    const creditAccounts = accounts.filter((a) => a.is_credit);

    return (<section className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-bold text-slate-900">
            Accounts &amp; Balances
          </h2>
          <p className="text-xs text-slate-500">
            Live liquid balances, credit limits, and historical account tracking
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button type="button" onClick={() => onPayBill(creditAccounts[0] || null)} className="rounded-lg border border-amber-300 bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-800 hover:bg-amber-100">
            Record Bill Payment
          </button>
          <button type="button" onClick={onAddAccount} className="rounded-lg border border-indigo-300 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100">
            + Add Account / Payment Method
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="rounded-xl bg-emerald-50/70 border border-emerald-200 p-4 shadow-sm">
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">
            Total Liquid Cash
          </p>
          <p className={`mt-1 text-2xl font-bold ${Number(summary.total_liquid_cash) >= 0 ? "text-emerald-800" : "text-rose-600"}`}>
            {formatINR(summary.total_liquid_cash)}
          </p>
          <p className="mt-1 text-xs text-emerald-700/80">
            Across {liquidAccounts.length} bank, wallet &amp; gift card accounts
          </p>
        </div>

        <div className="rounded-xl bg-amber-50/70 border border-amber-200 p-4 shadow-sm">
          <p className="text-xs font-semibold uppercase tracking-wide text-amber-800">
            Total Credit Dues
          </p>
          <p className="mt-1 text-2xl font-bold text-amber-900">
            {formatINR(summary.total_credit_dues)}
          </p>
          <p className="mt-1 text-xs text-amber-800/80">
            Across {creditAccounts.length} credit card &amp; pay-later accounts
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {liquidAccounts.map((acc) => {
            const bal = Number(acc.current_balance || 0);
            return (<div key={acc.id} className="rounded-2xl bg-white border border-[#E5E7EB] p-3.5 shadow-sm flex flex-col justify-between">
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <p className="text-sm font-semibold text-slate-900">
                      {acc.name}
                    </p>
                    <span className={`inline-block mt-0.5 rounded px-1.5 py-0.5 text-[10px] font-medium ${acc.account_category === "cash" ? "bg-emerald-50 text-emerald-700" : "bg-slate-100 text-slate-600"}`}>
                      {acc.account_category === "cash" ? "💵 " : ""}
                      {CATEGORY_LABELS[acc.account_category] || acc.account_category}
                    </span>
                  </div>
                  <button type="button" onClick={() => onEditBalanceOrLimit(acc)} className="text-[11px] font-medium text-indigo-600 hover:underline shrink-0">
                    Set Balance
                  </button>
                </div>
                <p className={`mt-3 text-lg font-bold tabular-nums ${bal >= 0 ? "text-slate-900" : "text-rose-600"}`}>
                  {formatINR(acc.current_balance)}
                </p>
              </div>
              <div className="mt-2 flex items-center justify-between gap-2">
                <p className="text-[11px] text-slate-400">
                  Opening: {formatINR(acc.opening_balance)}
                </p>
                {acc.account_category === "cash" && onReconcileCash && (<button type="button" onClick={() => onReconcileCash(acc)} className="text-[11px] font-semibold text-emerald-700 hover:underline">
                    Reconcile
                  </button>)}
              </div>
            </div>);
        })}

        {creditAccounts.map((acc) => {
            const hasLimit = acc.credit_limit !== null && acc.credit_limit !== undefined;
            const used = Number(acc.used_amount || 0);
            const avail = hasLimit ? Number(acc.available_credit || 0) : null;
            const pct = acc.utilization_percent !== null ? Number(acc.utilization_percent) : 0;
            const barWidth = Math.min(100, Math.max(0, pct));
            const isOverLimit = hasLimit && avail < 0;

            return (<div key={acc.id} className="rounded-2xl bg-white border border-[#E5E7EB] p-3.5 shadow-sm flex flex-col justify-between">
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <p className="text-sm font-semibold text-slate-900">
                      {acc.name}
                    </p>
                    <span className="inline-block mt-0.5 rounded bg-amber-50 px-1.5 py-0.5 text-[10px] font-medium text-amber-700">
                      {CATEGORY_LABELS[acc.account_category] || acc.account_category}
                    </span>
                  </div>
                  <button type="button" onClick={() => onEditBalanceOrLimit(acc)} className="text-[11px] font-medium text-indigo-600 hover:underline shrink-0">
                    {hasLimit ? "Edit Limit" : "Set Limit"}
                  </button>
                </div>

                {hasLimit ? (<div className="mt-2.5 space-y-1.5">
                    <div className="flex items-baseline justify-between text-xs">
                      <span className="text-slate-500">Available</span>
                      <span className={`font-bold ${isOverLimit ? "text-rose-600" : "text-emerald-700"}`}>
                        {formatINR(acc.available_credit)}
                      </span>
                    </div>
                    <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                      <div className={`h-full transition-all ${getUtilizationBarColor(pct)}`} style={{ width: `${barWidth}%` }}/>
                    </div>
                    <div className="flex items-center justify-between text-[11px] text-slate-500">
                      <span>Used: {formatINR(used)}</span>
                      <span>Limit: {formatINR(acc.credit_limit)}</span>
                    </div>
                  </div>) : (<div className="mt-3 space-y-1.5">
                    <p className="text-xs text-slate-600">
                      Used: <span className="font-semibold text-amber-700">{formatINR(used)}</span>
                    </p>
                    <button type="button" onClick={() => onEditBalanceOrLimit(acc)} className="w-full rounded-md border border-dashed border-amber-300 bg-amber-50/50 py-1 text-[11px] font-medium text-amber-800 hover:bg-amber-50">
                      + Set Credit Limit (₹)
                    </button>
                  </div>)}
              </div>

              <div className="mt-2.5 pt-2 border-t border-slate-100 flex justify-end">
                <button type="button" onClick={() => onPayBill(acc)} className="text-[11px] font-semibold text-amber-700 hover:text-amber-900">
                  Pay Bill →
                </button>
              </div>
            </div>);
        })}
      </div>
    </section>);
}
