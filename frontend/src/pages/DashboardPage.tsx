import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Category,
  deleteTransaction,
  downloadTransactionsCsv,
  fetchCategories,
  fetchSummary,
  fetchTransactions,
  SummaryResponse,
  Transaction,
  TransactionFilters,
} from "../api/expenses";
import DailyGroupedList from "../components/DailyGroupedList";
import FilterBar from "../components/FilterBar";
import SummaryCards from "../components/SummaryCards";
import TransactionFormModal from "../components/TransactionFormModal";
import AnalyticsView from "../components/analytics/AnalyticsView";
import { useAuth } from "../context/AuthContext";

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState<"ledger" | "analytics">("ledger");
  const [categories, setCategories] = useState<Category[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [summary, setSummary] = useState<SummaryResponse | null>(null);
  const [filters, setFilters] = useState<TransactionFilters>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingTx, setEditingTx] = useState<Transaction | null>(null);

  const hasActiveFilters = useMemo(
    () => Object.values(filters).some((v) => Boolean(v)),
    [filters]
  );

  const availableYears = useMemo(() => {
    const currentYear = new Date().getFullYear();
    const years = new Set<number>([currentYear, currentYear - 1, currentYear + 1]);
    summary?.yearly_totals.forEach((y) => {
      if (y.year) years.add(y.year);
    });
    return Array.from(years).sort((a, b) => b - a);
  }, [summary]);

  const loadCategories = useCallback(async () => {
    const data = await fetchCategories();
    setCategories(data);
  }, []);

  const loadLedger = useCallback(async () => {
    setError(null);
    if (
      filters.start_date &&
      filters.end_date &&
      filters.start_date > filters.end_date
    ) {
      setError("Start date cannot be after End date.");
      return;
    }
    setLoading(true);
    try {
      const [txData, summaryData] = await Promise.all([
        fetchTransactions(filters),
        fetchSummary(filters),
      ]);
      setTransactions(txData.results);
      setSummary(summaryData);
    } catch {
      setError("Failed to load transactions. Please try again.");
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    loadCategories();
  }, [loadCategories]);

  useEffect(() => {
    loadLedger();
  }, [loadLedger]);

  const handleDelete = async (tx: Transaction) => {
    if (!window.confirm(`Delete ₹${tx.amount} (${tx.category_name}) on ${tx.transaction_date}?`)) {
      return;
    }
    await deleteTransaction(tx.id);
    loadLedger();
  };

  const handleExportFiltered = async () => {
    await downloadTransactionsCsv(filters, "expenses_filtered.csv");
  };

  const handleExportYear = async () => {
    const targetYear = filters.year || String(new Date().getFullYear());
    await downloadTransactionsCsv(
      { year: targetYear },
      `expenses_${targetYear}.csv`
    );
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="bg-white border-b border-slate-200">
        <div className="mx-auto max-w-6xl px-4 py-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-xl font-bold text-slate-900">
              Expense Tracker (₹)
            </h1>
            <p className="text-xs text-slate-500">
              Signed in as <span className="font-medium">{user?.username}</span>
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleExportFiltered}
              className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
            >
              Export Filtered CSV
            </button>
            <button
              type="button"
              onClick={handleExportYear}
              className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50"
            >
              Export Year CSV ({filters.year || new Date().getFullYear()})
            </button>
            <button
              type="button"
              onClick={() => {
                setEditingTx(null);
                setIsFormOpen(true);
              }}
              className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              + Add Entry
            </button>
            <button
              type="button"
              onClick={logout}
              className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-medium text-slate-600 hover:bg-slate-100"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-6 space-y-6">
        <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1 shadow-sm">
          <button
            type="button"
            onClick={() => setActiveTab("ledger")}
            className={`rounded-lg px-4 py-1.5 text-sm font-medium ${
              activeTab === "ledger"
                ? "bg-indigo-600 text-white"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Ledger
          </button>
          <button
            type="button"
            onClick={() => setActiveTab("analytics")}
            className={`rounded-lg px-4 py-1.5 text-sm font-medium ${
              activeTab === "analytics"
                ? "bg-indigo-600 text-white"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Analytics &amp; Graphs
          </button>
        </div>

        {activeTab === "analytics" ? (
          <AnalyticsView
            categories={categories}
            availableYears={availableYears}
          />
        ) : (
          <>
            <SummaryCards summary={summary} />

            <FilterBar
              filters={filters}
              categories={categories}
              availableYears={availableYears}
              onChange={setFilters}
              onClear={() => setFilters({})}
            />

            {error && (
              <div className="rounded-lg bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
                {error}
              </div>
            )}

            {loading ? (
              <div className="rounded-xl bg-white border border-slate-200 p-8 text-center text-sm text-slate-500">
                Loading transactions...
              </div>
            ) : (
              <DailyGroupedList
                transactions={transactions}
                dailyTotals={summary?.daily_totals || []}
                onEdit={(tx) => {
                  setEditingTx(tx);
                  setIsFormOpen(true);
                }}
                onDelete={handleDelete}
                onClearFilters={() => setFilters({})}
                hasActiveFilters={hasActiveFilters}
              />
            )}
          </>
        )}
      </main>

      <TransactionFormModal
        isOpen={isFormOpen}
        onClose={() => setIsFormOpen(false)}
        categories={categories}
        onCategoryCreated={(cat) => setCategories((prev) => [...prev, cat])}
        onSaved={loadLedger}
        editingTransaction={editingTx}
      />
    </div>
  );
}
