import { useCallback, useEffect, useMemo, useState } from "react";
import {
    bulkDeleteTransactions,
    deleteTransaction,
    downloadTransactionsCsv,
    fetchAccounts,
    fetchAnalytics,
    fetchCategories,
    fetchEmis,
    fetchMerchantRules,
    fetchPaymentWays,
    fetchSummary,
    fetchTransactions,
    PAYMENT_WAYS,
} from "../api/expenses";
import AccountBalanceModal from "../components/AccountBalanceModal";
import AccountsOverview from "../components/AccountsOverview";
import ActiveEmis from "../components/ActiveEmis";
import AddAccountModal from "../components/AddAccountModal";
import BillRepaymentModal from "../components/BillRepaymentModal";
import BulkActionBar from "../components/BulkActionBar";
import BulkTagModal from "../components/BulkTagModal";
import ConvertToEmiModal from "../components/ConvertToEmiModal";
import DailyGroupedList from "../components/DailyGroupedList";
import ImportStatementModal from "../components/ImportStatementModal";
import MerchantRulesDrawer from "../components/MerchantRulesDrawer";
import MultiFilterBar from "../components/MultiFilterBar";
import PayEmiModal from "../components/PayEmiModal";
import QuickEntryBar from "../components/QuickEntryBar";
import ReconcileCashModal from "../components/ReconcileCashModal";
import SummaryCards from "../components/SummaryCards";
import TransactionFormModal from "../components/TransactionFormModal";
import AnalyticsView from "../components/analytics/AnalyticsView";
import AccountsQuickStrip from "../components/dashboard/AccountsQuickStrip";
import CategoryDonutChart from "../components/dashboard/CategoryDonutChart";
import KpiSparklineCard from "../components/dashboard/KpiSparklineCard";
import SpendingTrendChart from "../components/dashboard/SpendingTrendChart";
import AppShell from "../components/layout/AppShell";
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
    const [activeNav, setActiveNav] = useState("dashboard");
    const [darkMode, setDarkMode] = useState(() => localStorage.getItem("vault_dark") === "1");
    const [categories, setCategories] = useState([]);
    const [selectablePaymentWays, setSelectablePaymentWays] = useState(
        PAYMENT_WAYS.map((name) => ({ name, is_default: true }))
    );
    const [filterPaymentWays, setFilterPaymentWays] = useState(PAYMENT_WAYS);
    const [transactions, setTransactions] = useState([]);
    const [filteredTotals, setFilteredTotals] = useState(null);
    const [summary, setSummary] = useState(null);
    const [dashAnalytics, setDashAnalytics] = useState(null);
    const [filters, setFilters] = useState(readFiltersFromUrl);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const [isFormOpen, setIsFormOpen] = useState(false);
    const [editingTx, setEditingTx] = useState(null);
    const [accountsData, setAccountsData] = useState(null);
    const [editingAccount, setEditingAccount] = useState(null);
    const [reconcilingAccount, setReconcilingAccount] = useState(null);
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

    useEffect(() => {
        document.documentElement.classList.toggle("dark", darkMode);
        localStorage.setItem("vault_dark", darkMode ? "1" : "0");
    }, [darkMode]);

    const creditAccountNames = useMemo(
        () => new Set((accountsData?.accounts || []).filter((a) => a.is_credit).map((a) => a.name)),
        [accountsData]
    );
    const hasActiveFilters = useMemo(() => Object.values(filters).some((v) => Boolean(v)), [filters]);
    const availableYears = useMemo(() => {
        const currentYear = new Date().getFullYear();
        const years = new Set([currentYear, currentYear - 1, currentYear + 1]);
        summary?.yearly_totals?.forEach((y) => {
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
            // Keep existing accounts state
        }
    }, []);

    const loadEmis = useCallback(async () => {
        try {
            const data = await fetchEmis();
            setEmis(data);
        }
        catch {
            // Keep existing EMIs state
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
        if (filters.start_date && filters.end_date && filters.start_date > filters.end_date) {
            setError("Start date cannot be after End date.");
            return;
        }
        if (filters.min_amount && filters.max_amount && Number(filters.min_amount) > Number(filters.max_amount)) {
            setError("Min amount cannot be greater than Max amount.");
            return;
        }
        setLoading(true);
        try {
            const now = new Date();
            const [txData, summaryData, anaData] = await Promise.all([
                fetchTransactions(filters),
                fetchSummary(filters),
                fetchAnalytics({ year: String(now.getFullYear()) }),
            ]);
            setTransactions(txData.results);
            setFilteredTotals(txData.filtered_totals || null);
            setSummary(summaryData);
            setDashAnalytics(anaData);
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

    const refreshAll = () => {
        loadLedger();
        loadAccounts();
        loadEmis();
    };

    const handleDelete = async (tx) => {
        if (!window.confirm(`Delete ₹${tx.amount} (${tx.category_name}) on ${tx.transaction_date}?`)) {
            return;
        }
        await deleteTransaction(tx.id);
        refreshAll();
    };

    const handleNav = (navId) => {
        setActiveNav(navId);
        if (navId === "transfers") {
            setFilters((prev) => ({ ...prev, entry_type: "transfer" }));
        }
        else if (navId === "transactions" && filters.entry_type === "transfer") {
            setFilters((prev) => ({ ...prev, entry_type: "" }));
        }
    };

    const handleAction = (action) => {
        if (action === "rules")
            setIsRulesDrawerOpen(true);
        if (action === "import")
            setIsImportOpen(true);
        if (action === "theme")
            setDarkMode((v) => !v);
    };

    // Computed KPI metrics for Row 1
    const totalLiquidCash = accountsData?.summary?.total_liquid_cash || "0.00";
    const totalCreditDues = accountsData?.summary?.total_credit_dues || "0.00";
    const totalAvailableCredit = useMemo(() => {
        const list = accountsData?.accounts || [];
        return list
            .filter((a) => a.is_credit && a.available_credit !== null)
            .reduce((acc, a) => acc + Number(a.available_credit || 0), 0);
    }, [accountsData]);

    const activeEmis = useMemo(() => emis.filter((e) => e.status === "active"), [emis]);
    const emiMonthlyCommitment = useMemo(
        () => activeEmis.reduce((acc, e) => acc + Number(e.monthly_emi || 0), 0),
        [activeEmis]
    );
    const emiRemainingPrincipal = useMemo(
        () => activeEmis.reduce((acc, e) => acc + Number(e.remaining_principal || 0), 0),
        [activeEmis]
    );

    const currentMonthSpend = useMemo(() => {
        const now = new Date();
        const m = summary?.monthly_totals?.find(
            (row) => row.year === now.getFullYear() && row.month === now.getMonth() + 1
        );
        return m ? m.outflows : summary?.total_outflows || "0.00";
    }, [summary]);

    const dailySpark = useMemo(
        () => (summary?.daily_totals || [])
            .slice(0, 12)
            .reverse()
            .map((d) => ({ v: Number(d.outflows) || 0 })),
        [summary]
    );

    const listProps = {
        transactions,
        dailyTotals: summary?.daily_totals || [],
        creditAccountNames,
        selectedIds,
        selectAllMatching,
        filteredCount: filteredTotals?.count || transactions.length,
        onToggleSelect: (id) => {
            setSelectAllMatching(false);
            setSelectedIds((prev) => {
                const next = new Set(prev);
                if (next.has(id))
                    next.delete(id);
                else
                    next.add(id);
                return next;
            });
        },
        onToggleSelectAllOnPage: () => {
            setSelectAllMatching(false);
            const allSelected = transactions.length > 0 && transactions.every((tx) => selectedIds.has(tx.id));
            setSelectedIds(allSelected ? new Set() : new Set(transactions.map((tx) => tx.id)));
        },
        onToggleSelectAllMatching: () => setSelectAllMatching((v) => !v),
        onEdit: (tx) => {
            setEditingTx(tx);
            setIsFormOpen(true);
        },
        onDelete: handleDelete,
        onConvertToEmi: (tx) => setConvertingTx(tx),
        onClearFilters: () => setFilters({}),
        hasActiveFilters,
    };

    return (<AppShell activeNav={activeNav} txCount={filteredTotals?.count || transactions.length} activeEmiCount={activeEmis.length} user={user} searchValue={filters.search || ""} darkMode={darkMode} onNavigate={handleNav} onAction={handleAction} onSearchChange={(val) => {
            setFilters((prev) => ({ ...prev, search: val }));
            if (val && activeNav === "dashboard") {
                setActiveNav("transactions");
            }
        }} onAddTransaction={() => {
            setEditingTx(null);
            setIsFormOpen(true);
        }} onOpenImport={() => setIsImportOpen(true)} onToggleDarkMode={() => setDarkMode((v) => !v)} onLogout={logout}>
      {activeNav === "analytics" && (<AnalyticsView categories={categories} paymentWays={filterPaymentWays} availableYears={availableYears}/>)}

      {activeNav === "accounts" && (<AccountsOverview accountsData={accountsData} onEditBalanceOrLimit={(acc) => setEditingAccount(acc)} onPayBill={(acc) => {
                setRepayTargetAccount(acc);
                setIsRepayOpen(true);
            }} onAddAccount={() => setIsAddAccountOpen(true)} onReconcileCash={(acc) => setReconcilingAccount(acc)}/>)}

      {activeNav === "emis" && (<ActiveEmis emis={emis} onPayInstallment={(plan, inst) => {
                setPayingEmiPlan(plan);
                setPayingInstallment(inst);
            }}/>)}

      {activeNav === "dashboard" && (<>
          {/* Row 1: 4-Column KPI Sparkline Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <KpiSparklineCard title="Total Liquid Balance" value={totalLiquidCash} subtitle="SBI + Kotak + Wallet + Gift Card + Cash" badgeText="Liquid" badgeTone="emerald" icon="₹" sparkData={dailySpark} sparkColor="#16A34A"/>
            <KpiSparklineCard title="Credit & Pay-Later Dues" value={totalCreditDues} subtitle="ICICI + Amazon + Flipkart" badgeText={`Avail ₹${totalAvailableCredit.toLocaleString("en-IN")}`} badgeTone="amber" icon="💳" sparkData={dailySpark} sparkColor="#F59E0B"/>
            <KpiSparklineCard title="Total Monthly Spend" value={currentMonthSpend} subtitle="Current month outflows" badgeText="This Month" badgeTone="rose" icon="📉" sparkData={dailySpark} sparkColor="#E11D48"/>
            <KpiSparklineCard title="Active EMIs" value={emiMonthlyCommitment.toFixed(2)} subtitle={`Remaining Principal: ₹${emiRemainingPrincipal.toLocaleString("en-IN")}`} badgeText={`${activeEmis.length} active`} badgeTone="slate" icon="📅" sparkData={dailySpark} sparkColor="#6366F1"/>
          </div>

          {/* Row 2: 8/4 Split Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            <div className="lg:col-span-8">
              <SpendingTrendChart dailyTotals={summary?.daily_totals || []} monthlyTotals={summary?.monthly_totals || []}/>
            </div>
            <div className="lg:col-span-4">
              <CategoryDonutChart categoryBreakdown={dashAnalytics?.category_breakdown || []}/>
            </div>
          </div>

          {/* Row 3: Accounts & Quick-Action Strip */}
          <AccountsQuickStrip accounts={accountsData?.accounts || []} onEditBalanceOrLimit={(acc) => setEditingAccount(acc)} onPayBill={(acc) => {
                setRepayTargetAccount(acc);
                setIsRepayOpen(true);
            }} onOpenBulkTag={() => {
                setActiveNav("transactions");
                setIsBulkTagOpen(true);
            }} onOpenRules={() => setIsRulesDrawerOpen(true)} onQuickTransfer={() => setActiveNav("transactions")} onQuickSplit={() => setActiveNav("transactions")}/>

          {/* Recent Activity Preview */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-slate-900 dark:text-white">
                Recent Transactions
              </h2>
              <button type="button" onClick={() => setActiveNav("transactions")} className="text-xs font-semibold text-[#16A34A] hover:underline">
                View All Transactions →
              </button>
            </div>
            {loading ? (<div className="rounded-2xl bg-white dark:bg-[#111315] border border-[#E5E7EB] dark:border-[#1F2429] p-8 text-center text-sm text-slate-500">
                Loading transactions...
              </div>) : (<DailyGroupedList {...listProps} transactions={transactions.slice(0, 10)}/>)}
          </div>
        </>)}

      {(activeNav === "transactions" || activeNav === "transfers") && (<>
          <QuickEntryBar categories={categories} accounts={accountsData?.accounts || []} paymentWays={selectablePaymentWays} onCategoryCreated={(cat) => setCategories((prev) => [...prev, cat])} onSaved={refreshAll}/>

          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap gap-2">
              <button type="button" onClick={() => downloadTransactionsCsv(filters, "expenses_filtered.csv")} className="rounded-xl border border-[#E5E7EB] bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
                Export Filtered CSV
              </button>
              <button type="button" onClick={() => {
                const yr = filters.year || String(new Date().getFullYear());
                downloadTransactionsCsv({ year: yr }, `expenses_${yr}.csv`);
            }} className="rounded-xl border border-[#E5E7EB] bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
                Export Year CSV
              </button>
            </div>
            <button type="button" onClick={() => setIsRulesDrawerOpen(true)} className="rounded-xl border border-teal-300 bg-teal-50 px-3 py-1.5 text-xs font-semibold text-teal-800 hover:bg-teal-100">
              Auto-Tag Rules ({merchantRules.length})
            </button>
          </div>

          <MultiFilterBar filters={filters} categories={categories} paymentWays={filterPaymentWays} filteredTotals={filteredTotals} onChange={setFilters} onClear={() => setFilters({})}/>

          {error && (<div className="rounded-xl bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
              {error}
            </div>)}

          {loading ? (<div className="rounded-2xl bg-white border border-[#E5E7EB] p-8 text-center text-sm text-slate-500">
              Loading transactions...
            </div>) : (<DailyGroupedList {...listProps}/>)}

          <SummaryCards summary={summary}/>
        </>)}

      <TransactionFormModal isOpen={isFormOpen} onClose={() => setIsFormOpen(false)} categories={categories} paymentWays={selectablePaymentWays} creditAccountNames={creditAccountNames} onCategoryCreated={(cat) => setCategories((prev) => [...prev, cat])} onPaymentWayCreated={(pw) => {
            setSelectablePaymentWays((prev) => [...prev, pw]);
            setFilterPaymentWays((prev) => (prev.includes(pw.name) ? prev : [...prev, pw.name]));
        }} onSaved={refreshAll} editingTransaction={editingTx}/>

      <AccountBalanceModal account={editingAccount} onClose={() => setEditingAccount(null)} onSaved={loadAccounts}/>

      <ReconcileCashModal account={reconcilingAccount} onClose={() => setReconcilingAccount(null)} onReconciled={refreshAll}/>

      <BillRepaymentModal isOpen={isRepayOpen} initialCreditAccount={repayTargetAccount} accounts={accountsData?.accounts || []} onClose={() => setIsRepayOpen(false)} onSaved={loadAccounts}/>

      <AddAccountModal isOpen={isAddAccountOpen} onClose={() => setIsAddAccountOpen(false)} onCreated={() => {
            loadAccounts();
            loadPaymentWays();
        }}/>

      <ConvertToEmiModal transaction={convertingTx} onClose={() => setConvertingTx(null)} onConverted={refreshAll}/>

      <PayEmiModal emiPlan={payingEmiPlan} installment={payingInstallment} accounts={accountsData?.accounts || []} onClose={() => {
            setPayingEmiPlan(null);
            setPayingInstallment(null);
        }} onPaid={refreshAll}/>

      <ImportStatementModal isOpen={isImportOpen} onClose={() => setIsImportOpen(false)} onCommitted={refreshAll}/>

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
            refreshAll();
        }} onClearSelection={() => {
            setSelectedIds(new Set());
            setSelectAllMatching(false);
        }}/>

      <BulkTagModal isOpen={isBulkTagOpen} selectedIds={selectedIds} selectAllMatching={selectAllMatching} filters={filters} filteredCount={filteredTotals?.count || transactions.length} categories={categories} accounts={accountsData?.accounts || []} onClose={() => setIsBulkTagOpen(false)} onSaved={() => {
            setSelectedIds(new Set());
            setSelectAllMatching(false);
            refreshAll();
            loadMerchantRules();
        }}/>

      <MerchantRulesDrawer isOpen={isRulesDrawerOpen} rules={merchantRules} categories={categories} accounts={accountsData?.accounts || []} onClose={() => setIsRulesDrawerOpen(false)} onChanged={loadMerchantRules}/>
    </AppShell>);
}
