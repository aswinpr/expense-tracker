import { useEffect, useState } from "react";
import { updateAccount } from "../api/expenses";

export default function AccountBalanceModal({ account, onClose, onSaved }) {
    const [value, setValue] = useState("");
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);

    useEffect(() => {
        if (!account)
            return;
        if (account.is_credit) {
            setValue(account.credit_limit !== null && account.credit_limit !== undefined
                ? String(account.credit_limit)
                : "");
        }
        else {
            setValue(account.opening_balance !== undefined ? String(account.opening_balance) : "0.00");
        }
        setError(null);
    }, [account]);

    if (!account) {
        return null;
    }

    const fieldLabel = account.is_credit ? "Credit Limit (₹)" : "Opening Balance (₹)";

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError(null);
        const num = Number(value);
        if (value.trim() === "" || Number.isNaN(num) || num < 0) {
            setError(`Please enter a valid non-negative ${fieldLabel}.`);
            return;
        }
        setSaving(true);
        try {
            const payload = account.is_credit
                ? { credit_limit: num.toFixed(2) }
                : { opening_balance: num.toFixed(2) };
            await updateAccount(account.id, payload);
            onSaved();
            onClose();
        }
        catch (err) {
            setError(err?.response?.data?.detail || "Failed to update account.");
        }
        finally {
            setSaving(false);
        }
    };

    return (<div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 px-4">
      <div className="w-full max-w-sm rounded-2xl bg-white p-5 shadow-xl space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-slate-900">
            {account.is_credit ? "Set Credit Limit" : "Set Opening Balance"}
          </h3>
          <button type="button" onClick={onClose} className="text-sm text-slate-400 hover:text-slate-600">
            ✕
          </button>
        </div>

        <p className="text-xs text-slate-600">
          Account: <span className="font-semibold text-slate-900">{account.name}</span>
        </p>

        {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
            {error}
          </div>)}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700">
              {fieldLabel}
            </label>
            <input type="number" step="0.01" min="0" required value={value} onChange={(e) => setValue(e.target.value)} placeholder="0.00" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"/>
          </div>

          <div className="flex justify-end gap-2">
            <button type="button" onClick={onClose} className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
              Cancel
            </button>
            <button type="submit" disabled={saving} className="rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
              {saving ? "Saving..." : "Save"}
            </button>
          </div>
        </form>
      </div>
    </div>);
}
