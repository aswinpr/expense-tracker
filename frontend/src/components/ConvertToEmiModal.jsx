import { useEffect, useMemo, useState } from "react";
import { convertTransactionToEmi } from "../api/expenses";
import { formatINR } from "../utils/currency";

const TENURE_PRESETS = [3, 6, 9, 12, 18, 24];

export default function ConvertToEmiModal({ transaction, onClose, onConverted }) {
    const [tenure, setTenure] = useState(6);
    const [mode, setMode] = useState("rate");
    const [interestRate, setInterestRate] = useState("0");
    const [flatEmi, setFlatEmi] = useState("");
    const [processingFee, setProcessingFee] = useState("0");
    const [startDate, setStartDate] = useState("");
    const [title, setTitle] = useState("");
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);

    useEffect(() => {
        if (!transaction)
            return;
        setTenure(6);
        setMode("rate");
        setInterestRate("0");
        setFlatEmi("");
        setProcessingFee("0");
        setStartDate(transaction.transaction_date);
        setTitle(transaction.notes || transaction.category_name || "");
        setError(null);
    }, [transaction]);

    const preview = useMemo(() => {
        if (!transaction)
            return null;
        const p = Number(transaction.amount) || 0;
        const n = Math.max(1, Number(tenure) || 1);
        const fee = Math.max(0, Number(processingFee) || 0);
        let monthlyEmi = 0;
        let totalInterest = 0;

        if (mode === "flat") {
            monthlyEmi = Math.max(0, Number(flatEmi) || 0);
            totalInterest = Math.max(0, monthlyEmi * n - p);
        }
        else {
            const annual = Math.max(0, Number(interestRate) || 0);
            if (annual === 0) {
                monthlyEmi = p / n;
                totalInterest = 0;
            }
            else {
                const r = annual / 1200;
                const factor = Math.pow(1 + r, n);
                monthlyEmi = (p * r * factor) / (factor - 1);
                totalInterest = Math.max(0, monthlyEmi * n - p);
            }
        }
        return {
            monthlyEmi,
            totalInterest,
            fee,
            totalPayable: p + totalInterest + fee,
        };
    }, [transaction, tenure, mode, interestRate, flatEmi, processingFee]);

    if (!transaction) {
        return null;
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError(null);
        const n = Number(tenure);
        if (!Number.isInteger(n) || n < 1) {
            setError("Tenure must be at least 1 month.");
            return;
        }
        const payload = {
            tenure_months: n,
            processing_fee: (Number(processingFee) || 0).toFixed(2),
            start_date: startDate,
            title: title.trim(),
        };
        if (mode === "flat") {
            const flatVal = Number(flatEmi);
            if (!flatVal || flatVal <= 0) {
                setError("Enter a valid positive Flat Monthly EMI.");
                return;
            }
            payload.flat_monthly_emi = flatVal.toFixed(2);
            payload.interest_rate = "0.00";
        }
        else {
            const rateVal = Number(interestRate);
            if (Number.isNaN(rateVal) || rateVal < 0) {
                setError("Interest rate cannot be negative.");
                return;
            }
            payload.interest_rate = rateVal.toFixed(2);
        }

        setSaving(true);
        try {
            await convertTransactionToEmi(transaction.id, payload);
            onConverted();
            onClose();
        }
        catch (err) {
            setError(err?.response?.data?.detail || "Failed to convert transaction to EMI.");
        }
        finally {
            setSaving(false);
        }
    };

    return (<div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 px-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-5 shadow-xl space-y-4 max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-slate-900">Convert to EMI</h3>
          <button type="button" onClick={onClose} className="text-sm text-slate-400 hover:text-slate-600">
            ✕
          </button>
        </div>

        <div className="rounded-lg bg-slate-50 border border-slate-200 px-3 py-2 text-xs text-slate-600 flex items-center justify-between">
          <span>
            <span className="font-semibold text-slate-900">{transaction.payment_way}</span>
            {" · "}
            {transaction.category_name}
          </span>
          <span className="font-bold text-slate-900">{formatINR(transaction.amount)}</span>
        </div>

        {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
            {error}
          </div>)}

        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700">
              Item / Plan Title
            </label>
            <input type="text" maxLength={120} value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Laptop, Phone, Monitor" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700">
              Tenure (Months)
            </label>
            <div className="mt-1 flex flex-wrap gap-1.5">
              {TENURE_PRESETS.map((m) => (<button key={m} type="button" onClick={() => setTenure(m)} className={`rounded-md border px-2.5 py-1 text-xs font-medium ${Number(tenure) === m
                ? "border-indigo-600 bg-indigo-50 text-indigo-700"
                : "border-slate-300 text-slate-600 hover:bg-slate-50"}`}>
                  {m}m
                </button>))}
              <input type="number" min="1" max="120" value={tenure} onChange={(e) => setTenure(e.target.value)} className="w-16 rounded-md border border-slate-300 px-2 py-1 text-xs"/>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <div className="flex items-center justify-between">
                <label className="block text-xs font-medium text-slate-700">
                  {mode === "rate" ? "Interest (% p.a.)" : "Flat Monthly EMI (₹)"}
                </label>
                <button type="button" onClick={() => setMode(mode === "rate" ? "flat" : "rate")} className="text-[11px] font-medium text-indigo-600 hover:underline">
                  {mode === "rate" ? "Use Flat EMI" : "Use Rate %"}
                </button>
              </div>
              {mode === "rate" ? (<input type="number" step="0.01" min="0" value={interestRate} onChange={(e) => setInterestRate(e.target.value)} placeholder="0.00 (No-Cost)" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>) : (<input type="number" step="0.01" min="1" value={flatEmi} onChange={(e) => setFlatEmi(e.target.value)} placeholder="e.g. 3500.00" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>)}
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-700">
                Processing Fee (₹)
              </label>
              <input type="number" step="0.01" min="0" value={processingFee} onChange={(e) => setProcessingFee(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700">
              First Installment Date
            </label>
            <input type="date" required value={startDate} onChange={(e) => setStartDate(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
          </div>

          {preview && (<div className="rounded-xl bg-indigo-50/70 border border-indigo-200 p-3 space-y-1 text-xs">
              <div className="flex justify-between">
                <span className="text-indigo-800">Estimated Monthly EMI</span>
                <span className="font-bold text-indigo-950">{formatINR(preview.monthlyEmi)}</span>
              </div>
              <div className="flex justify-between text-indigo-700">
                <span>Total Interest + Fee</span>
                <span>{formatINR(preview.totalInterest + preview.fee)}</span>
              </div>
              <div className="flex justify-between text-indigo-900 font-semibold border-t border-indigo-200 pt-1">
                <span>Total Payable ({tenure}m)</span>
                <span>{formatINR(preview.totalPayable)}</span>
              </div>
            </div>)}

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={onClose} className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
              Cancel
            </button>
            <button type="submit" disabled={saving} className="rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
              {saving ? "Converting..." : "Convert to EMI"}
            </button>
          </div>
        </form>
      </div>
    </div>);
}
