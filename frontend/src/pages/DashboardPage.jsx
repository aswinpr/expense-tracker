import { useCallback, useEffect, useMemo, useState } from "react";
import { bulkDeleteTransactions, deleteTransaction, downloadTransactionsCsv, fetchAccounts, fetchCategories, fetchEmis, fetchMerchantRules, fetchPaymentWays, fetchSummary, fetchTransactions, PAYMENT_WAYS, } from "../api/expenses";
import AccountBalanceModal from "../components/AccountBalanceModal";
import AccountsOverview from "../components/AccountsOverview";
import ActiveEmis from "../components/ActiveEmis";
import AddAccountModal from "../components/AddAccountModal";
import BillRepaymentModal from "../components/BillRepaymentModal";
import BulkActionBar from "../components/BulkActionBar";
import BulkTagModal from "../components/BulkTagModal";
import ConvertToEmiModal from "../components/ConvertToEmiModal";
import PayEmiModal from "../components/PayEmiModal";
import DailyGroupedList from "../components/DailyGroupedList";
import ImportStatementModal from "../components/ImportStatementModal";
import MerchantRulesDrawer from "../components/MerchantRulesDrawer";
import MultiFilterBar from "../components/MultiFilterBar";
import QuickEntryBar from "../components/QuickEntryBar";
import SummaryCards from "../components/SummaryCards";
import TransactionFormModal from "../components/TransactionFormModal";
import AnalyticsView from "../components/analytics/AnalyticsView";
import { useAuth } from "../context/AuthContext";

const FILTER_URL_KEYS = [
    "payment_ways",
    "categories",
    "entry_type",
    "start_date",
    "end_date",
    "min_amount",
    "max_amount",
    "search",
];

function readFiltersFromUrl() {
    const params = new URLSearchParams(window.location.search);
    const next = {};
    FILTER_URL_KEYS.forEach((key) => {
        const val = params.get(key);
        if (val)
            next[key] = val;
    });
    return next;
}
export default function DashboardPage() {
    const { user, logout } = useAuth();
    const [activeTab, setActiveTab] = useState("ledger");
    const [categories, setCategories] = useState([]);
    const [selectablePaymentWays, setSelectablePaymentWays] = useState(
        PAYMENT_WAYS.map((name) => ({ name, is_default: true }))
    );
    const [filterPaymentWays, setFilterPaymentWays] = useState(PAYMENT_WAYS);
    const [transactions, setTransactions] = useState([]);
    const [filteredTotals, setFilteredTotals] = useState(null);
    const [summary, setSummary] = useState(null);
    const [filters, setFilters] = useState(readFiltersFromUrl);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [isFormOpen, setIsFormOpen] = useState(false);
    const [editingTx, setEditingTx] = useState(null);
    const [accountsData, setAccountsData] = useState(null);
    const [editingAccount, setEditingAccount] = useState(null);
    const [isRepayOpen, setIsRepayOpen] = useState(false);
    const [repayTargetAccount, setRepayTargetAccount] = useState(null);
    const [isAddAccountOpen, setIsAddAccountOpen] = useState(false);
    const [emis, setEmis] = useState([]);
    const [convertingTx, setConvertingTx] = useState(null);
    const [payingEmiPlan, setPayingEmiPlan] = useState(null);
    const [payingInstallment, setPayingInstallment] = useState(null);
    const [isImportOpen, setIsImportOpen] = useState(false);
    const [selectedIds, setSelectedIds] = useState(new Set());
    const [selectAllMatching, setSelectAllMatching] = useState(false);
    const [isBulkTagOpen, setIsBulkTagOpen] = useState(false);
    const [merchantRules, setMerchantRules] = useState([]);
    const [isRulesDrawerOpen, setIsRulesDrawerOpen] = useState(false);
    const creditAccountNames = useMemo(() => new Set((accountsData?.accounts || []).filter((a) => a.is_credit).map((a) => a.name)), [accountsData]);
    const hasActiveFilters = useMemo(() => Object.values(filters).some((v) => Boolean(v)), [filters]);
    const availableYears = useMemo(() => {
        const currentYear = new Date().getFullYear();
        const years = new Set([currentYear, currentYear - 1, currentYear + 1]);
        summary?.yearly_totals.forEach((y) => {
            if (y.year)
                years.add(y.year);
        });
        return Array.from(years).sort((a, b) => b - a);
    }, [summary]);
    const loadCategories = useCallback(async () => {
        const data = await fetchCategories();
        setCategories(data);
    }, []);
    const loadPaymentWays = useCallback(async () => {
        const data = await fetchPaymentWays();
        if (Array.isArray(data)) {
            setSelectablePaymentWays(data);
            setFilterPaymentWays(data.map((w) => (typeof w === "string" ? w : w.name)));
        }
        else {
            setSelectablePaymentWays(data.selectable_options || []);
            setFilterPaymentWays(data.filter_options || []);
        }
    }, []);
    const loadAccounts = useCallback(async () => {
        try {
            const data = await fetchAccounts();
            setAccountsData(data);
        }
        catch {
            // Keep existing accounts state if transient error occurs
        }
    }, []);
    const loadEmis = useCallback(async () => {
        try {
            const data = await fetchEmis();
            setEmis(data);
        }
        catch {
            // Keep existing EMIs state if transient error occurs
        }
    }, []);
    const loadMerchantRules = useCallback(async () => {
        try {
            const data = await fetchMerchantRules();
            setMerchantRules(Array.isArray(data) ? data : data?.results || []);
        }
        catch {
            // Keep existing rules state
        }
    }, []);
    const loadLedger = useCallback(async () => {
        setError(null);
        if (filters.start_date &&
            filters.end_date &&
            filters.start_date > filters.end_date) {
            setError("Start date cannot be after End date.");
            return;
        }
        if (filters.min_amount &&
            filters.max_amount &&
            Number(filters.min_amount) > Number(filters.max_amount)) {
            setError("Min amount cannot be greater than Max amount.");
            return;
        }
        setLoading(true);
        try {
            const [txData, summaryData] = await Promise.all([
                fetchTransactions(filters),
                fetchSummary(filters),
            ]);
            setTransactions(txData.results);
            setFilteredTotals(txData.filtered_totals || null);
            setSummary(summaryData);
        }
        catch {
            setError("Failed to load transactions. Please try again.");
        }
        finally {
            setLoading(false);
        }
    }, [filters]);
    useEffect(() => {
        loadCategories();
        loadPaymentWays();
        loadAccounts();
        loadEmis();
        loadMerchantRules();
    }, [loadCategories, loadPaymentWays, loadAccounts, loadEmis, loadMerchantRules]);
    useEffect(() => {
        const params = new URLSearchParams();
        FILTER_URL_KEYS.forEach((key) => {
            if (filters[key])
                params.set(key, filters[key]);
        });
        const qs = params.toString();
        const nextUrl = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
        window.history.replaceState(null, "", nextUrl);
    }, [filters]);
    useEffect(() => {
        loadLedger();
    }, [loadLedger]);
    const handleDelete = async (tx) => {
        if (!window.confirm(`Delete ₹${tx.amount} (${tx.category_name}) on ${tx.transaction_date}?`)) {
            return;
        }
        await deleteTransaction(tx.id);
        loadLedger();
        loadAccounts();
    };
    const handleExportFiltered = async () => {
        await downloadTransactionsCsv(filters, "expenses_filtered.csv");
    };
    const handleExportYear = async () => {
        const targetYear = filters.year || String(new Date().getFullYear());
        await downloadTransactionsCsv({ year: targetYear }, `expenses_${targetYear}.csv`);
    };
    return (<div className="min-h-screen bg-slate-50">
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
            <button type="button" onClick={() => setIsRulesDrawerOpen(true)} className="rounded-lg border border-teal-300 bg-teal-50 px-3 py-2 text-xs font-semibold text-teal-800 hover:bg-teal-100">
              Auto-Tag Rules
            </button>
            <button type="button" onClick={() => setIsImportOpen(true)} className="rounded-lg border border-indigo-300 bg-indigo-50 px-3 py-2 text-xs font-semibold text-indigo-700 hover:bg-indigo-100">
              Import Statement
            </button>
            <button type="button" onClick={handleExportFiltered} className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50">
              Export Filtered CSV
            </button>
            <button type="button" onClick={handleExportYear} className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-slate-50">
              Export Year CSV ({filters.year || new Date().getFullYear()})
            </button>
            <button type="button" onClick={() => {
            setEditingTx(null);
            setIsFormOpen(true);
        }} className="rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700">
              + Add Entry
            </button>
            <button type="button" onClick={logout} className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-medium text-slate-600 hover:bg-slate-100">
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-6 space-y-6">
        <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1 shadow-sm">
          <button type="button" onClick={() => setActiveTab("ledger")} className={`rounded-lg px-4 py-1.5 text-sm font-medium ${activeTab === "ledger"
            ? "bg-indigo-600 text-white"
            : "text-slate-600 hover:text-slate-900"}`}>
            Ledger
          </button>
          <button type="button" onClick={() => setActiveTab("analytics")} className={`rounded-lg px-4 py-1.5 text-sm font-medium ${activeTab === "analytics"
            ? "bg-indigo-600 text-white"
            : "text-slate-600 hover:text-slate-900"}`}>
            Analytics &amp; Graphs
          </button>
        </div>

        {activeTab === "analytics" ? (<AnalyticsView categories={categories} paymentWays={filterPaymentWays} availableYears={availableYears}/>) : (<>
            <QuickEntryBar categories={categories} accounts={accountsData?.accounts || []} paymentWays={selectablePaymentWays} onCategoryCreated={(cat) => setCategories((prev) => [...prev, cat])} onSaved={() => {
                loadLedger();
                loadAccounts();
                loadEmis();
            }}/>

            <AccountsOverview accountsData={accountsData} onEditBalanceOrLimit={(acc) => setEditingAccount(acc)} onPayBill={(acc) => {
                setRepayTargetAccount(acc);
                setIsRepayOpen(true);
            }} onAddAccount={() => setIsAddAccountOpen(true)}/>

            <ActiveEmis emis={emis} onPayInstallment={(plan, inst) => {
                setPayingEmiPlan(plan);
                setPayingInstallment(inst);
            }}/>

            <SummaryCards summary={summary}/>

            <MultiFilterBar filters={filters} categories={categories} paymentWays={filterPaymentWays} filteredTotals={filteredTotals} onChange={setFilters} onClear={() => setFilters({})}/>

            {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
                {error}
              </div>)}

            {loading ? (<div className="rounded-xl bg-white border border-slate-200 p-8 text-center text-sm text-slate-500">
                Loading transactions...
              </div>) : (<DailyGroupedList transactions={transactions} dailyTotals={summary?.daily_totals || []} creditAccountNames={creditAccountNames} selectedIds={selectedIds} selectAllMatching={selectAllMatching} filteredCount={filteredTotals?.count || transactions.length} onToggleSelect={(id) => {
                    setSelectAllMatching(false);
                    setSelectedIds((prev) => {
                        const next = new Set(prev);
                        if (next.has(id))
                            next.delete(id);
                        else
                            next.add(id);
                        return next;
                    });
                }} onToggleSelectAllOnPage={() => {
                    setSelectAllMatching(false);
                    const allSelected = transactions.length > 0 && transactions.every((tx) => selectedIds.has(tx.id));
                    setSelectedIds(allSelected ? new Set() : new Set(transactions.map((tx) => tx.id)));
                }} onToggleSelectAllMatching={() => setSelectAllMatching((v) => !v)} onEdit={(tx) => {
                    setEditingTx(tx);
                    setIsFormOpen(true);
                }} onDelete={handleDelete} onConvertToEmi={(tx) => setConvertingTx(tx)} onClearFilters={() => setFilters({})} hasActiveFilters={hasActiveFilters}/>)}
          </>)}
      </main>

      <TransactionFormModal isOpen={isFormOpen} onClose={() => setIsFormOpen(false)} categories={categories} paymentWays={selectablePaymentWays} creditAccountNames={creditAccountNames} onCategoryCreated={(cat) => setCategories((prev) => [...prev, cat])} onPaymentWayCreated={(pw) => {
            setSelectablePaymentWays((prev) => [...prev, pw]);
            setFilterPaymentWays((prev) => (prev.includes(pw.name) ? prev : [...prev, pw.name]));
        }} onSaved={() => {
            loadLedger();
            loadAccounts();
            loadEmis();
        }} editingTransaction={editingTx}/>

      <AccountBalanceModal account={editingAccount} onClose={() => setEditingAccount(null)} onSaved={loadAccounts}/>

      <BillRepaymentModal isOpen={isRepayOpen} initialCreditAccount={repayTargetAccount} accounts={accountsData?.accounts || []} onClose={() => setIsRepayOpen(false)} onSaved={loadAccounts}/>

      <AddAccountModal isOpen={isAddAccountOpen} onClose={() => setIsAddAccountOpen(false)} onCreated={() => {
            loadAccounts();
            loadPaymentWays();
        }}/>

      <ConvertToEmiModal transaction={convertingTx} onClose={() => setConvertingTx(null)} onConverted={() => {
            loadEmis();
            loadAccounts();
            loadLedger();
        }}/>

      <PayEmiModal emiPlan={payingEmiPlan} installment={payingInstallment} accounts={accountsData?.accounts || []} onClose={() => {
            setPayingEmiPlan(null);
            setPayingInstallment(null);
        }} onPaid={() => {
            loadEmis();
            loadAccounts();
            loadLedger();
        }}/>

      <ImportStatementModal isOpen={isImportOpen} onClose={() => setIsImportOpen(false)} onCommitted={() => {
            loadLedger();
            loadAccounts();
            loadEmis();
        }}/>

      <BulkActionBar selectedCount={selectedIds.size} selectAllMatching={selectAllMatching} filteredCount={filteredTotals?.count || transactions.length} onOpenBulkTag={() => setIsBulkTagOpen(true)} onBulkDelete={async () => {
            const count = selectAllMatching ? (filteredTotals?.count || transactions.length) : selectedIds.size;
            if (!window.confirm(`Delete ${count} selected transactions?`))
                return;
            await bulkDeleteTransactions({
                transaction_ids: selectAllMatching ? [] : Array.from(selectedIds),
                apply_to_filtered: selectAllMatching,
                filters: selectAllMatching ? filters : {},
            });
            setSelectedIds(new Set());
            setSelectAllMatching(false);
            loadLedger();
            loadAccounts();
        }} onClearSelection={() => {
            setSelectedIds(new Set());
            setSelectAllMatching(false);
        }}/>

      <BulkTagModal isOpen={isBulkTagOpen} selectedIds={selectedIds} selectAllMatching={selectAllMatching} filters={filters} filteredCount={filteredTotals?.count || transactions.length} categories={categories} accounts={accountsData?.accounts || []} onClose={() => setIsBulkTagOpen(false)} onSaved={() => {
            setSelectedIds(new Set());
            setSelectAllMatching(false);
            loadLedger();
            loadAccounts();
            loadMerchantRules();
        }}/>

      <MerchantRulesDrawer isOpen={isRulesDrawerOpen} rules={merchantRules} categories={categories} accounts={accountsData?.accounts || []} onClose={() => setIsRulesDrawerOpen(false)} onChanged={loadMerchantRules}/>
    </div>);
}
