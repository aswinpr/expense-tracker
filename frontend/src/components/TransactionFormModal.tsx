import React, { useEffect, useState } from "react";
import {
  Category,
  createTransaction,
  PAYMENT_WAYS,
  PaymentWay,
  Transaction,
  updateTransaction,
} from "../api/expenses";
import { getTodayISO, isValidPositiveDecimal } from "../utils/currency";
import CustomCategoryModal from "./CustomCategoryModal";

interface TransactionFormModalProps {
  isOpen: boolean;
  onClose: () => void;
  categories: Category[];
  onCategoryCreated: (category: Category) => void;
  onSaved: () => void;
  editingTransaction?: Transaction | null;
}

export default function TransactionFormModal({
  isOpen,
  onClose,
  categories,
  onCategoryCreated,
  onSaved,
  editingTransaction,
}: TransactionFormModalProps) {
  const [amount, setAmount] = useState("");
  const [transactionDate, setTransactionDate] = useState(getTodayISO());
  const [categoryId, setCategoryId] = useState<string>("");
  const [paymentWay, setPaymentWay] = useState<PaymentWay>("GPay UPI");
  const [notes, setNotes] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [showCustomCategory, setShowCustomCategory] = useState(false);

  useEffect(() => {
    if (!isOpen) return;
    if (editingTransaction) {
      setAmount(editingTransaction.amount);
      setTransactionDate(editingTransaction.transaction_date);
      setCategoryId(String(editingTransaction.category));
      setPaymentWay(editingTransaction.payment_way);
      setNotes(editingTransaction.notes || "");
    } else {
      setAmount("");
      setTransactionDate(getTodayISO());
      setCategoryId(categories[0] ? String(categories[0].id) : "");
      setPaymentWay("GPay UPI");
      setNotes("");
    }
    setError(null);
  }, [isOpen, editingTransaction, categories]);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!isValidPositiveDecimal(amount)) {
      setError(
        "Enter a valid positive amount in ₹ with up to 2 decimal places (e.g. 450.00)."
      );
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
      } else {
        await createTransaction(payload);
      }
      onSaved();
      onClose();
    } catch (err: unknown) {
      const data = (err as { response?: { data?: Record<string, string[] | string> } })
        ?.response?.data;
      if (data && typeof data === "object") {
        const first = Object.values(data).flat()[0];
        setError(typeof first === "string" ? first : "Failed to save entry.");
      } else {
        setError("Failed to save entry.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <>
      <div className="fixed inset-0 z-40 flex items-center justify-center bg-slate-900/50 px-4">
        <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-900">
              {editingTransaction ? "Edit Entry" : "Add Expense / Inflow"}
            </h2>
            <button
              type="button"
              onClick={onClose}
              className="text-slate-400 hover:text-slate-600 text-sm"
            >
              ✕
            </button>
          </div>

          {error && (
            <div className="mt-3 rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-4 space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700">
                  Amount (₹)
                </label>
                <input
                  type="text"
                  inputMode="decimal"
                  required
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  placeholder="0.00"
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700">
                  Date
                </label>
                <input
                  type="date"
                  required
                  value={transactionDate}
                  onChange={(e) => setTransactionDate(e.target.value)}
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between">
                <label className="block text-sm font-medium text-slate-700">
                  For What
                </label>
                <button
                  type="button"
                  onClick={() => setShowCustomCategory(true)}
                  className="text-xs font-medium text-indigo-600 hover:underline"
                >
                  + Add Custom
                </button>
              </div>
              <select
                required
                value={categoryId}
                onChange={(e) => setCategoryId(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
              >
                {categories.map((cat) => (
                  <option key={cat.id} value={cat.id}>
                    {cat.name}
                    {cat.is_default ? "" : " (Custom)"}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700">
                Payment Way
              </label>
              <select
                required
                value={paymentWay}
                onChange={(e) => setPaymentWay(e.target.value as PaymentWay)}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
              >
                {PAYMENT_WAYS.map((way) => (
                  <option key={way} value={way}>
                    {way}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700">
                Optional Note
              </label>
              <textarea
                rows={2}
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Add details (optional)..."
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={onClose}
                className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={submitting}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
              >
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

      <CustomCategoryModal
        isOpen={showCustomCategory}
        onClose={() => setShowCustomCategory(false)}
        onCreated={(created) => {
          onCategoryCreated(created);
          setCategoryId(String(created.id));
        }}
      />
    </>
  );
}
