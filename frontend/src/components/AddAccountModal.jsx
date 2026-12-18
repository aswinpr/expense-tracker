import { useState } from "react";
import { createAccount } from "../api/expenses";

export default function AddAccountModal({ isOpen, onClose, onCreated }) {
    const [name, setName] = useState("");
    const [accountType, setAccountType] = useState("liquid");
    const [subCategory, setSubCategory] = useState("bank");
    const [initialAmount, setInitialAmount] = useState("");
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);

    if (!isOpen) {
        return null;
    }

    const handleTypeChange = (type) => {
        setAccountType(type);
        setSubCategory(type === "credit" ? "credit_card" : "bank");
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError(null);
        const trimmed = name.trim();
        if (!trimmed) {
            setError("Account name cannot be empty.");
            return;
        }
        if (trimmed.length > 50) {
            setError("Account name cannot exceed 50 characters.");
            return;
        }
        const payload = {
            name: trimmed,
            account_category: subCategory,
        };
        if (initialAmount.trim() !== "") {
            const num = Number(initialAmount);
            if (Number.isNaN(num) || num < 0) {
                setError("Initial balance / limit must be non-negative.");
                return;
            }
            if (accountType === "credit") {
                payload.credit_limit = num.toFixed(2);
            }
            else {
                payload.opening_balance = num.toFixed(2);
            }
        }
        setSaving(true);
        try {
            const created = await createAccount(payload);
            setName("");
            setInitialAmount("");
            setError(null);
            onCreated(created);
            onClose();
        }
        catch (err) {
            const msg = err?.response?.data?.name?.[0] ||
                err?.response?.data?.detail ||
                "Failed to create account.";
            setError(msg);
        }
        finally {
            setSaving(false);
        }
    };

    return (<div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 px-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-5 shadow-xl space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-slate-900">
            + Add Account / Payment Method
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
              Account / Payment Method Name
            </label>
            <input type="text" maxLength={50} required value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. HDFC Credit Card, Paytm Wallet" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700">
              Account Type
            </label>
            <div className="mt-1 grid grid-cols-2 gap-2">
              <button type="button" onClick={() => handleTypeChange("liquid")} className={`rounded-lg border px-3 py-2 text-xs font-medium ${accountType === "liquid"
            ? "border-indigo-600 bg-indigo-50 text-indigo-700"
            : "border-slate-300 bg-white text-slate-700"}`}>
                Bank / Wallet / Gift Card
              </button>
              <button type="button" onClick={() => handleTypeChange("credit")} className={`rounded-lg border px-3 py-2 text-xs font-medium ${accountType === "credit"
            ? "border-indigo-600 bg-indigo-50 text-indigo-700"
            : "border-slate-300 bg-white text-slate-700"}`}>
                Credit Card / Pay Later
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700">
                Category
              </label>
              <select value={subCategory} onChange={(e) => setSubCategory(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-sm">
                {accountType === "liquid" ? (<>
                    <option value="bank">Bank Account</option>
                    <option value="wallet">Wallet</option>
                    <option value="gift_card">Gift Card</option>
                    <option value="cash">Cash</option>
                  </>) : (<>
                    <option value="credit_card">Credit Card</option>
                    <option value="pay_later">Pay Later</option>
                  </>)}
              </select>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-700">
                {accountType === "credit" ? "Credit Limit (₹)" : "Opening Balance (₹)"}
              </label>
              <input type="number" step="0.01" min="0" value={initialAmount} onChange={(e) => setInitialAmount(e.target.value)} placeholder="Optional (0.00)" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
            </div>
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={onClose} className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
              Cancel
            </button>
            <button type="submit" disabled={saving} className="rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
              {saving ? "Adding..." : "Add Account"}
            </button>
          </div>
        </form>
      </div>
    </div>);
}
