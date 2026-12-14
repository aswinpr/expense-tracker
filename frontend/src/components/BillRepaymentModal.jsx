import { useEffect, useState } from "react";
import { repayAccount } from "../api/expenses";
import { getTodayISO, isValidPositiveDecimal } from "../utils/currency";

export default function BillRepaymentModal({ isOpen, initialCreditAccount, accounts = [], onClose, onSaved, }) {
    const creditAccounts = accounts.filter((a) => a.is_credit);
    const liquidAccounts = accounts.filter((a) => !a.is_credit);

    const [creditAccountId, setCreditAccountId] = useState("");
    const [sourceAccountId, setSourceAccountId] = useState("");
    const [amount, setAmount] = useState("");
    const [repaymentDate, setRepaymentDate] = useState(getTodayISO());
    const [notes, setNotes] = useState("");
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);

    useEffect(() => {
        if (!isOpen)
            return;
        const target = initialCreditAccount || creditAccounts[0];
        setCreditAccountId(target ? String(target.id) : "");
        setSourceAccountId(liquidAccounts[0] ? String(liquidAccounts[0].id) : "");
        setAmount(target && Number(target.used_amount) > 0 ? String(target.used_amount) : "");
        setRepaymentDate(getTodayISO());
        setNotes("");
        setError(null);
    }, [isOpen, initialCreditAccount]);

    if (!isOpen) {
        return null;
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError(null);
        if (!creditAccountId) {
            setError("Please select a Credit Card or Pay Later account.");
            return;
        }
        if (!isValidPositiveDecimal(amount)) {
            setError("Enter a valid positive amount (up to 2 decimal places).");
            return;
        }
        setSaving(true);
        try {
            await repayAccount(creditAccountId, {
                amount: Number(amount).toFixed(2),
                repayment_date: repaymentDate,
                source_account: sourceAccountId ? Number(sourceAccountId) : null,
                notes: notes.trim(),
            });
            onSaved();
            onClose();
        }
        catch (err) {
            setError(err?.response?.data?.detail || "Failed to record bill payment.");
        }
        finally {
            setSaving(false);
        }
    };

    return (<div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 px-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-5 shadow-xl space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-slate-900">
            Record Credit / Pay Later Bill Payment
          </h3>
          <button type="button" onClick={onClose} className="text-sm text-slate-400 hover:text-slate-600">
            ✕
          </button>
        </div>

        {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
            {error}
          </div>)}

        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700">
              Pay Off Account
            </label>
            <select required value={creditAccountId} onChange={(e) => setCreditAccountId(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm">
              {creditAccounts.map((acc) => (<option key={acc.id} value={acc.id}>
                  {acc.name} (Used: ₹{acc.used_amount})
                </option>))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700">
              Paid From (Optional Bank / Wallet)
            </label>
            <select value={sourceAccountId} onChange={(e) => setSourceAccountId(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm">
              <option value="">External / Do not deduct liquid account</option>
              {liquidAccounts.map((acc) => (<option key={acc.id} value={acc.id}>
                  {acc.name} (Bal: ₹{acc.current_balance})
                </option>))}
            </select>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700">
                Amount (₹)
              </label>
              <input type="number" step="0.01" min="0.01" required value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="0.00" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700">
                Payment Date
              </label>
              <input type="date" required value={repaymentDate} onChange={(e) => setRepaymentDate(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700">
              Notes (Optional)
            </label>
            <input type="text" value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="e.g. Monthly statement bill" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={onClose} className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
              Cancel
            </button>
            <button type="submit" disabled={saving} className="rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
              {saving ? "Recording..." : "Record Payment"}
            </button>
          </div>
        </form>
      </div>
    </div>);
}
