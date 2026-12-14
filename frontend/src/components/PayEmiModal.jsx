import { useEffect, useState } from "react";
import { payEmiInstallment } from "../api/expenses";
import { formatINR, getTodayISO } from "../utils/currency";

export default function PayEmiModal({ emiPlan, installment, accounts = [], onClose, onPaid, }) {
    const liquidAccounts = accounts.filter((a) => !a.is_credit);
    const [paidFromId, setPaidFromId] = useState("");
    const [paidDate, setPaidDate] = useState(getTodayISO());
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);

    const targetInstallment = installment || emiPlan?.installments?.find((i) => !i.is_paid) || null;

    useEffect(() => {
        if (!emiPlan)
            return;
        setPaidFromId(liquidAccounts[0] ? String(liquidAccounts[0].id) : "");
        setPaidDate(getTodayISO());
        setError(null);
    }, [emiPlan, installment]);

    if (!emiPlan || !targetInstallment) {
        return null;
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError(null);
        setSaving(true);
        try {
            await payEmiInstallment(emiPlan.id, {
                installment_id: targetInstallment.id,
                paid_from_account: paidFromId ? Number(paidFromId) : null,
                paid_date: paidDate,
            });
            onPaid();
            onClose();
        }
        catch (err) {
            setError(err?.response?.data?.detail || "Failed to record EMI payment.");
        }
        finally {
            setSaving(false);
        }
    };

    return (<div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 px-4">
      <div className="w-full max-w-sm rounded-2xl bg-white p-5 shadow-xl space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-slate-900">
            Pay EMI Installment #{targetInstallment.installment_number}
          </h3>
          <button type="button" onClick={onClose} className="text-sm text-slate-400 hover:text-slate-600">
            ✕
          </button>
        </div>

        <div className="rounded-lg bg-slate-50 border border-slate-200 p-3 text-xs space-y-1">
          <p className="font-semibold text-slate-900">
            {emiPlan.title || emiPlan.account_name}
          </p>
          <div className="flex justify-between text-slate-600">
            <span>Principal (restores credit limit)</span>
            <span>{formatINR(targetInstallment.principal_component)}</span>
          </div>
          <div className="flex justify-between text-slate-600">
            <span>Interest + Fee</span>
            <span>
              {formatINR(Number(targetInstallment.interest_component) + Number(targetInstallment.fee_component))}
            </span>
          </div>
          <div className="flex justify-between font-bold text-slate-900 border-t border-slate-200 pt-1">
            <span>Total Payable</span>
            <span>{formatINR(targetInstallment.total_amount)}</span>
          </div>
        </div>

        {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
            {error}
          </div>)}

        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700">
              Pay From Bank / Wallet Account
            </label>
            <select value={paidFromId} onChange={(e) => setPaidFromId(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm">
              <option value="">External / Do not deduct liquid account</option>
              {liquidAccounts.map((acc) => (<option key={acc.id} value={acc.id}>
                  {acc.name} (Bal: {formatINR(acc.current_balance)})
                </option>))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700">
              Payment Date
            </label>
            <input type="date" required value={paidDate} onChange={(e) => setPaidDate(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={onClose} className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
              Cancel
            </button>
            <button type="submit" disabled={saving} className="rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
              {saving ? "Paying..." : "Confirm Payment"}
            </button>
          </div>
        </form>
      </div>
    </div>);
}
