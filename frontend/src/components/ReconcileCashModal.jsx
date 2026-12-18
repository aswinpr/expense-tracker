import { useEffect, useState } from "react";
import { reconcileCashAccount } from "../api/expenses";
import { formatINR } from "../utils/currency";

export default function ReconcileCashModal({ account, onClose, onReconciled }) {
    const [actualBalance, setActualBalance] = useState("");
    const [notes, setNotes] = useState("Cash reconciliation adjustment");
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);

    useEffect(() => {
        if (account) {
            setActualBalance(account.current_balance ?? "0.00");
            setNotes("Cash reconciliation adjustment");
            setError(null);
        }
    }, [account]);

    if (!account) {
        return null;
    }

    const appBal = Number(account.current_balance || 0);
    const parsedActual = actualBalance === "" ? NaN : Number(actualBalance);
    const isValidActual = !Number.isNaN(parsedActual) && parsedActual >= 0;
    const diff = isValidActual ? Number((parsedActual - appBal).toFixed(2)) : 0;
    const isZeroDiff = isValidActual && diff === 0;

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!isValidActual) {
            setError("Enter a valid physical cash amount (₹0.00 or more).");
            return;
        }
        if (isZeroDiff) {
            onClose();
            return;
        }
        setSaving(true);
        setError(null);
        try {
            await reconcileCashAccount(account.id, {
                actual_balance: parsedActual.toFixed(2),
                create_adjustment: true,
                notes: notes.trim() || "Cash reconciliation adjustment",
            });
            onReconciled();
            onClose();
        }
        catch (err) {
            const msg = err?.response?.data?.detail || "Failed to reconcile cash balance.";
            setError(typeof msg === "string" ? msg : "Failed to reconcile cash balance.");
        }
        finally {
            setSaving(false);
        }
    };

    return (<div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl border border-slate-200 space-y-4">
        <div className="flex items-start justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              Count &amp; Adjust {account.name}
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Enter the actual physical cash in your wallet to sync your balance.
            </p>
          </div>
          <button type="button" onClick={onClose} className="text-sm text-slate-400 hover:text-slate-600">
            ✕
          </button>
        </div>

        <div className="rounded-xl bg-slate-50 border border-slate-200 p-3 flex items-center justify-between text-xs">
          <span className="text-slate-600 font-medium">Current App Balance</span>
          <span className="font-bold text-slate-900 tabular-nums">{formatINR(appBal)}</span>
        </div>

        {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
            {error}
          </div>)}

        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700">
              Actual Physical Cash (₹)
            </label>
            <input type="number" step="0.01" min="0" required value={actualBalance} onChange={(e) => setActualBalance(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold tabular-nums focus:border-emerald-600 focus:outline-none focus:ring-1 focus:ring-emerald-600"/>
          </div>

          {isValidActual && (<div className={`rounded-xl border p-3 text-xs ${isZeroDiff ? "bg-emerald-50 border-emerald-200 text-emerald-800" : diff < 0 ? "bg-amber-50 border-amber-200 text-amber-900" : "bg-sky-50 border-sky-200 text-sky-900"}`}>
              <div className="flex items-center justify-between font-semibold">
                <span>Difference (Actual − App)</span>
                <span className="tabular-nums">
                  {diff > 0 ? `+${formatINR(diff)}` : diff < 0 ? `-${formatINR(Math.abs(diff))}` : formatINR(0)}
                </span>
              </div>
              <p className="mt-1 text-[11px]">
                {isZeroDiff
                    ? "Your In-Hand Cash is already balanced. No adjustment needed."
                    : diff < 0
                        ? `Logs an Expense of ${formatINR(Math.abs(diff))} under "Cash Adjustment / Misc".`
                        : `Logs an Income of ${formatINR(diff)} under "Cash Adjustment / Misc".`}
              </p>
            </div>)}

          <div>
            <label className="block text-xs font-medium text-slate-700">Note</label>
            <input type="text" value={notes} onChange={(e) => setNotes(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-1.5 text-xs"/>
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={onClose} className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
              Cancel
            </button>
            <button type="submit" disabled={saving || !isValidActual || isZeroDiff} className="rounded-lg bg-[#16A34A] px-4 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-50">
              {saving ? "Adjusting..." : "Log Adjustment"}
            </button>
          </div>
        </form>
      </div>
    </div>);
}
