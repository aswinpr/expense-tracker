import React, { useEffect, useState } from "react";
import { createEmi, createPaymentWay, createTransaction, PAYMENT_WAYS, updateTransaction, } from "../api/expenses";
import { getTodayISO, isValidPositiveDecimal } from "../utils/currency";
import CustomCategoryModal from "./CustomCategoryModal";

const ADD_CUSTOM_PAYMENT_WAY = "__ADD_CUSTOM__";

export default function TransactionFormModal({ isOpen, onClose, categories, paymentWays = [], creditAccountNames, onCategoryCreated, onPaymentWayCreated, onSaved, editingTransaction, }) {
    const [amount, setAmount] = useState("");
    const [transactionDate, setTransactionDate] = useState(getTodayISO());
    const [categoryId, setCategoryId] = useState("");
    const [paymentWay, setPaymentWay] = useState(PAYMENT_WAYS[0]);
    const [notes, setNotes] = useState("");
    const [error, setError] = useState(null);
    const [submitting, setSubmitting] = useState(false);
    const [showCustomCategory, setShowCustomCategory] = useState(false);
    const [showCustomPaymentWay, setShowCustomPaymentWay] = useState(false);
    const [customPwName, setCustomPwName] = useState("");
    const [customPwType, setCustomPwType] = useState("expense");
    const [customPwSaving, setCustomPwSaving] = useState(false);
    const [customPwError, setCustomPwError] = useState(null);
    const [convertToEmi, setConvertToEmi] = useState(false);
    const [emiTenure, setEmiTenure] = useState(6);
    const [emiRate, setEmiRate] = useState("0");
    const [emiFee, setEmiFee] = useState("0");

    const basePaymentWayOptions = paymentWays.length > 0
        ? paymentWays
        : PAYMENT_WAYS.map((name) => ({ name, is_default: true }));
    const legacyOption = editingTransaction?.payment_way &&
        !basePaymentWayOptions.some((w) => w.name === editingTransaction.payment_way)
        ? [{ name: editingTransaction.payment_way, is_default: true, is_legacy: true }]
        : [];
    const paymentWayOptions = [...legacyOption, ...basePaymentWayOptions];
    useEffect(() => {
        if (!isOpen)
            return;
        if (editingTransaction) {
            setAmount(editingTransaction.amount);
            setTransactionDate(editingTransaction.transaction_date);
            setCategoryId(String(editingTransaction.category));
            setPaymentWay(editingTransaction.payment_way);
            setNotes(editingTransaction.notes || "");
        }
        else {
            setAmount("");
            setTransactionDate(getTodayISO());
            setCategoryId(categories[0] ? String(categories[0].id) : "");
            setPaymentWay(basePaymentWayOptions[0]?.name || PAYMENT_WAYS[0]);
            setNotes("");
        }
        setShowCustomPaymentWay(false);
        setCustomPwName("");
        setCustomPwType("expense");
        setCustomPwError(null);
        setConvertToEmi(false);
        setEmiTenure(6);
        setEmiRate("0");
        setEmiFee("0");
        setError(null);
    }, [isOpen, editingTransaction, categories]);

    const handlePaymentWaySelect = (value) => {
        if (value === ADD_CUSTOM_PAYMENT_WAY) {
            setShowCustomPaymentWay(true);
            setCustomPwError(null);
        }
        else {
            setShowCustomPaymentWay(false);
            setPaymentWay(value);
        }
    };

    const handleSaveCustomPaymentWay = async () => {
        const trimmed = customPwName.trim();
        if (!trimmed) {
            setCustomPwError("Payment way name cannot be empty.");
            return;
        }
        if (trimmed.length > 50) {
            setCustomPwError("Payment way name cannot exceed 50 characters.");
            return;
        }
        setCustomPwError(null);
        setCustomPwSaving(true);
        try {
            const created = await createPaymentWay(trimmed, customPwType);
            if (onPaymentWayCreated) {
                onPaymentWayCreated(created);
            }
            setPaymentWay(created.name);
            setCustomPwName("");
            setCustomPwType("expense");
            setShowCustomPaymentWay(false);
        }
        catch (err) {
            const data = err?.response?.data;
            setCustomPwError(data?.name?.[0] || data?.detail || "Could not create payment way.");
        }
        finally {
            setCustomPwSaving(false);
        }
    };
    if (!isOpen)
        return null;
    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!isValidPositiveDecimal(amount)) {
            setError("Enter a valid positive amount in ₹ with up to 2 decimal places (e.g. 450.00).");
            return;
        }
        if (!categoryId) {
            setError('Please select a "For What" category.');
            return;
        }
        setError(null);
        setSubmitting(true);
        try {
            const payload = {
                amount: amount.trim(),
                transaction_date: transactionDate,
                category: Number(categoryId),
                payment_way: paymentWay,
                notes: notes.trim(),
            };
            if (editingTransaction) {
                await updateTransaction(editingTransaction.id, payload);
            }
            else if (convertToEmi && creditAccountNames?.has(paymentWay)) {
                await createEmi({
                    payment_way: paymentWay,
                    category: Number(categoryId),
                    principal_amount: amount.trim(),
                    transaction_date: transactionDate,
                    tenure_months: Math.max(1, Number(emiTenure) || 6),
                    interest_rate: (Number(emiRate) || 0).toFixed(2),
                    processing_fee: (Number(emiFee) || 0).toFixed(2),
                    start_date: transactionDate,
                    title: notes.trim(),
                    notes: notes.trim(),
                });
            }
            else {
                await createTransaction(payload);
            }
            onSaved();
            onClose();
        }
        catch (err) {
            const data = err
                ?.response?.data;
            if (data && typeof data === "object") {
                const first = Object.values(data).flat()[0];
                setError(typeof first === "string" ? first : "Failed to save entry.");
            }
            else {
                setError("Failed to save entry.");
            }
        }
        finally {
            setSubmitting(false);
        }
    };
    return (<>
      <div className="fixed inset-0 z-40 flex items-center justify-center bg-slate-900/50 px-4">
        <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-900">
              {editingTransaction ? "Edit Entry" : "Add Expense / Inflow"}
            </h2>
            <button type="button" onClick={onClose} className="text-slate-400 hover:text-slate-600 text-sm">
              ✕
            </button>
          </div>

          {error && (<div className="mt-3 rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
              {error}
            </div>)}

          <form onSubmit={handleSubmit} className="mt-4 space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700">
                  Amount (₹)
                </label>
                <input type="text" inputMode="decimal" required value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="0.00" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"/>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">
                  Date
                </label>
                <input type="date" required value={transactionDate} onChange={(e) => setTransactionDate(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"/>
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between">
                <label className="block text-sm font-medium text-slate-700">
                  For What
                </label>
                <button type="button" onClick={() => setShowCustomCategory(true)} className="text-xs font-medium text-indigo-600 hover:underline">
                  + Add Custom
                </button>
              </div>
              <select required value={categoryId} onChange={(e) => setCategoryId(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500">
                {categories.map((cat) => (<option key={cat.id} value={cat.id}>
                    {cat.name}
                    {cat.is_default ? "" : " (Custom)"}
                  </option>))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700">
                Payment Way
              </label>
              <select required value={showCustomPaymentWay ? ADD_CUSTOM_PAYMENT_WAY : paymentWay} onChange={(e) => handlePaymentWaySelect(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500">
                {paymentWayOptions.map((way) => (<option key={way.name} value={way.name}>
                    {way.name}
                    {way.is_default === false ? " (Custom)" : ""}
                  </option>))}
                <option value={ADD_CUSTOM_PAYMENT_WAY}>+ Add Custom</option>
              </select>

              {showCustomPaymentWay && (<div className="mt-2 rounded-lg border border-indigo-200 bg-indigo-50/50 p-3 space-y-2">
                  <p className="text-xs font-medium text-slate-700">
                    New Custom Payment Way
                  </p>
                  {customPwError && (<p className="text-xs text-red-600">{customPwError}</p>)}
                  <div className="flex flex-col sm:flex-row gap-2">
                    <input type="text" maxLength={50} value={customPwName} onChange={(e) => setCustomPwName(e.target.value)} placeholder="e.g. HDFC Credit Card, Cash" className="flex-1 rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"/>
                    <select value={customPwType} onChange={(e) => setCustomPwType(e.target.value)} className="rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-sm">
                      <option value="expense">Expense</option>
                      <option value="income">Income</option>
                    </select>
                  </div>
                  <div className="flex justify-end gap-2">
                    <button type="button" onClick={() => {
                    setShowCustomPaymentWay(false);
                    setCustomPwError(null);
                }} className="rounded-md border border-slate-300 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50">
                      Cancel
                    </button>
                    <button type="button" disabled={customPwSaving} onClick={handleSaveCustomPaymentWay} className="rounded-md bg-indigo-600 px-3 py-1 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
                      {customPwSaving ? "Saving..." : "Save Option"}
                    </button>
                  </div>
                </div>)}
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700">
                Optional Note
              </label>
              <textarea rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Add details (optional)..." className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"/>
            </div>

            {!editingTransaction && creditAccountNames?.has(paymentWay) && (<div className="rounded-lg border border-indigo-200 bg-indigo-50/40 p-3 space-y-2">
                <label className="flex items-center gap-2 text-xs font-semibold text-indigo-900 cursor-pointer">
                  <input type="checkbox" checked={convertToEmi} onChange={(e) => setConvertToEmi(e.target.checked)} className="rounded border-slate-300 text-indigo-600"/>
                  Convert this purchase to monthly EMI
                </label>
                {convertToEmi && (<div className="grid grid-cols-3 gap-2 pt-1">
                    <div>
                      <label className="block text-[11px] font-medium text-slate-600">
                        Tenure (m)
                      </label>
                      <input type="number" min="1" max="120" value={emiTenure} onChange={(e) => setEmiTenure(e.target.value)} className="mt-0.5 w-full rounded border border-slate-300 bg-white px-2 py-1 text-xs"/>
                    </div>
                    <div>
                      <label className="block text-[11px] font-medium text-slate-600">
                        Rate % p.a.
                      </label>
                      <input type="number" step="0.01" min="0" value={emiRate} onChange={(e) => setEmiRate(e.target.value)} className="mt-0.5 w-full rounded border border-slate-300 bg-white px-2 py-1 text-xs"/>
                    </div>
                    <div>
                      <label className="block text-[11px] font-medium text-slate-600">
                        Fee (₹)
                      </label>
                      <input type="number" step="0.01" min="0" value={emiFee} onChange={(e) => setEmiFee(e.target.value)} className="mt-0.5 w-full rounded border border-slate-300 bg-white px-2 py-1 text-xs"/>
                    </div>
                  </div>)}
              </div>)}

            <div className="flex justify-end gap-2 pt-2">
              <button type="button" onClick={onClose} className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
                Cancel
              </button>
              <button type="submit" disabled={submitting} className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
                {submitting
            ? "Saving..."
            : editingTransaction
                ? "Save Changes"
                : "Save Entry"}
              </button>
            </div>
          </form>
        </div>
      </div>

      <CustomCategoryModal isOpen={showCustomCategory} onClose={() => setShowCustomCategory(false)} onCreated={(created) => {
            onCategoryCreated(created);
            setCategoryId(String(created.id));
        }}/>
    </>);
}
