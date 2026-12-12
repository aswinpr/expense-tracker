import React, { useState } from "react";
import { Category, createCategory } from "../api/expenses";

interface CustomCategoryModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCreated: (category: Category) => void;
}

export default function CustomCategoryModal({
  isOpen,
  onClose,
  onCreated,
}: CustomCategoryModalProps) {
  const [name, setName] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) {
      setError("Category name cannot be empty.");
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      const created = await createCategory(trimmed);
      setName("");
      onCreated(created);
      onClose();
    } catch (err: unknown) {
      const data = (err as { response?: { data?: { name?: string[]; detail?: string } } })
        ?.response?.data;
      setError(data?.name?.[0] || data?.detail || "Could not create category.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 px-4">
      <div className="w-full max-w-sm rounded-2xl bg-white p-6 shadow-xl">
        <h3 className="text-lg font-semibold text-slate-900">
          Add Custom Category
        </h3>
        <p className="mt-1 text-xs text-slate-500">
          Create a personal &quot;For What&quot; option for your account.
        </p>

        {error && (
          <div className="mt-3 rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-4 space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700">
              Category Name
            </label>
            <input
              type="text"
              maxLength={64}
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. Gifts, Rent, Investments"
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"
            />
          </div>
          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
            >
              {submitting ? "Adding..." : "Add Category"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
