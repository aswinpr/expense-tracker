import { useEffect, useMemo, useRef, useState } from "react";
import { createCategory, createTransaction, PAYMENT_WAYS } from "../api/expenses";
import { formatINR, getTodayISO, isValidPositiveDecimal } from "../utils/currency";

function getYesterdayISO() {
    const d = new Date();
    d.setDate(d.getDate() - 1);
    const yyyy = d.getFullYear();
    const mm = String(d.getMonth() + 1).padStart(2, "0");
    const dd = String(d.getDate()).padStart(2, "0");
    return `${yyyy}-${mm}-${dd}`;
}

export default function QuickEntryBar({ categories = [], accounts = [], paymentWays = [], onCategoryCreated, onSaved, }) {
    const [entryType, setEntryType] = useState("expense");
    const [amount, setAmount] = useState("");
    const [transactionDate, setTransactionDate] = useState(getTodayISO);
    const [categoryId, setCategoryId] = useState("");
    const [categorySearch, setCategorySearch] = useState("");
    const [showNewCat, setShowNewCat] = useState(false);
    const [newCatName, setNewCatName] = useState("");
    const [paymentWay, setPaymentWay] = useState(PAYMENT_WAYS[0]);
    const [destAccountId, setDestAccountId] = useState("");
    const [isSplit, setIsSplit] = useState(false);
    const [splitAccount1Id, setSplitAccount1Id] = useState("");
    const [splitAmount1, setSplitAmount1] = useState("");
    const [splitAccount2Id, setSplitAccount2Id] = useState("");
    const [notes, setNotes] = useState("");
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);
    const [toast, setToast] = useState(null);
    const [mobileOpen, setMobileOpen] = useState(false);

    const amountRef = useRef(null);
    const todayISO = getTodayISO();
    const yesterdayISO = getYesterdayISO();

    useEffect(() => {
        if (!categoryId && categories.length > 0) {
            setCategoryId(String(categories[0].id));
        }
    }, [categories, categoryId]);
    useEffect(() => {
        if (accounts.length >= 2) {
            if (!destAccountId)
                setDestAccountId(String(accounts[1].id));
            if (!splitAccount1Id)
                setSplitAccount1Id(String(accounts[0].id));
            if (!splitAccount2Id)
                setSplitAccount2Id(String(accounts[1].id));
        }
    }, [accounts, destAccountId, splitAccount1Id, splitAccount2Id]);

    useEffect(() => {
        const handleKeyDown = (e) => {
            if (e.key.toLowerCase() !== "n" || e.ctrlKey || e.metaKey || e.altKey)
                return;
            const tag = document.activeElement?.tagName;
            if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || document.activeElement?.isContentEditable) {
                return;
            }
            e.preventDefault();
            if (window.innerWidth < 768) {
                setMobileOpen(true);
            }
            setTimeout(() => amountRef.current?.focus(), 20);
        };
        window.addEventListener("keydown", handleKeyDown);
        return () => window.removeEventListener("keydown", handleKeyDown);
    }, []);

    const filteredCategories = useMemo(() => {
        const q = categorySearch.trim().toLowerCase();
        if (!q)
            return categories;
        return categories.filter((c) => c.name.toLowerCase().includes(q));
    }, [categories, categorySearch]);

    const liquidAccounts = useMemo(() => accounts.filter((a) => !a.is_credit), [accounts]);
    const creditAccounts = useMemo(() => accounts.filter((a) => a.is_credit), [accounts]);
    const accountNamesSet = useMemo(() => new Set(accounts.map((a) => a.name)), [accounts]);
    const extraCustomWays = useMemo(() => paymentWays.filter((w) => !accountNamesSet.has(w.name)), [paymentWays, accountNamesSet]);

    const incrementAmount = (delta) => {
        const cur = Number(amount) || 0;
        setAmount((cur + delta).toFixed(2));
        amountRef.current?.focus();
    };

    const handleCreateCategory = async () => {
        const trimmed = newCatName.trim();
        if (!trimmed)
            return;
        try {
            const created = await createCategory(trimmed);
            if (onCategoryCreated)
                onCategoryCreated(created);
            setCategoryId(String(created.id));
            setNewCatName("");
            setShowNewCat(false);
        }
        catch (err) {
            setError(err?.response?.data?.name?.[0] || "Could not create category.");
        }
    };

    const submitEntry = async (addAnother) => {
        if (!isValidPositiveDecimal(amount)) {
            setError("Enter a valid positive amount in ₹.");
            return;
        }
        setError(null);
        setSaving(true);
        try {
            let payload;
            if (entryType === "transfer") {
                const srcAcc = accounts.find((a) => a.name === paymentWay);
                if (!srcAcc || !destAccountId || String(srcAcc.id) === String(destAccountId)) {
                    setError("Select two different accounts for transfer.");
                    setSaving(false);
                    return;
                }
                payload = {
                    entry_type: "transfer",
                    amount: Number(amount).toFixed(2),
                    transaction_date: transactionDate,
                    source_account: srcAcc.id,
                    destination_account: Number(destAccountId),
                    notes: notes.trim(),
                };
            }
            else {
                if (!categoryId) {
                    setError("Select a category.");
                    setSaving(false);
                    return;
                }
                payload = {
                    amount: Number(amount).toFixed(2),
                    transaction_date: transactionDate,
                    category: Number(categoryId),
                    payment_way: paymentWay,
                    entry_type: entryType,
                    notes: notes.trim(),
                    apply_auto_tag: true,
                };
                if (entryType === "expense" && isSplit) {
                    const a1 = Number(splitAmount1) || 0;
                    const total = Number(amount) || 0;
                    const a2 = Number((total - a1).toFixed(2));
                    if (a1 <= 0 || a2 <= 0 || splitAccount1Id === splitAccount2Id) {
                        setError("Enter valid positive split amounts across two different accounts.");
                        setSaving(false);
                        return;
                    }
                    payload.splits = [
                        { account: Number(splitAccount1Id), amount: a1.toFixed(2) },
                        { account: Number(splitAccount2Id), amount: a2.toFixed(2) },
                    ];
                }
            }
            await createTransaction(payload);
            setAmount("");
            setSplitAmount1("");
            setNotes("");
            setToast("Saved!");
            setTimeout(() => setToast(null), 1800);
            onSaved();
            if (addAnother) {
                amountRef.current?.focus();
            }
            else {
                setMobileOpen(false);
            }
        }
        catch (err) {
            const data = err?.response?.data;
            const first = data && typeof data === "object" ? Object.values(data).flat()[0] : null;
            setError(typeof first === "string" ? first : "Failed to save entry.");
        }
        finally {
            setSaving(false);
        }
    };

    const handleFormSubmit = (e) => {
        e.preventDefault();
        submitEntry(false);
    };

    const cashAccount = accounts.find(
        (a) => a.account_category === "cash" || a.name === "In-Hand Cash"
    );
    const cashBalance = cashAccount ? Number(cashAccount.current_balance || 0) : 0;
    const enteredTotal = Number(amount) || 0;
    const splitA1 = Number(splitAmount1) || 0;
    const splitA2 = Number((enteredTotal - splitA1).toFixed(2));
    let cashSpendAmount = 0;
    if (entryType === "expense" && cashAccount) {
        if (!isSplit && paymentWay === cashAccount.name) {
            cashSpendAmount = enteredTotal;
        }
        else if (isSplit) {
            if (String(splitAccount1Id) === String(cashAccount.id)) {
                cashSpendAmount = splitA1;
            }
            else if (String(splitAccount2Id) === String(cashAccount.id)) {
                cashSpendAmount = splitA2;
            }
        }
    }
    const showLowCashWarning =
        entryType === "expense" &&
        cashAccount &&
        cashSpendAmount > 0 &&
        cashSpendAmount > cashBalance;

    const formContent = (<form onSubmit={handleFormSubmit} className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-0.5 text-xs">
          <button type="button" onClick={() => setEntryType("expense")} className={`rounded-md px-3 py-1 font-semibold ${entryType === "expense" ? "bg-rose-600 text-white" : "text-slate-600"}`}>
            Expense
          </button>
          <button type="button" onClick={() => setEntryType("income")} className={`rounded-md px-3 py-1 font-semibold ${entryType === "income" ? "bg-emerald-600 text-white" : "text-slate-600"}`}>
            Income
          </button>
          <button type="button" onClick={() => {
            setEntryType("transfer");
            setIsSplit(false);
        }} className={`rounded-md px-3 py-1 font-semibold ${entryType === "transfer" ? "bg-sky-600 text-white" : "text-slate-600"}`}>
            Transfer
          </button>
        </div>

        <div className="flex items-center gap-1.5 text-[11px] text-slate-500">
          <span className="hidden sm:inline">Shortcut: <kbd className="rounded border border-slate-300 bg-slate-100 px-1">N</kbd> Amount · <kbd className="rounded border border-slate-300 bg-slate-100 px-1">Enter</kbd> Save</span>
          {toast && (<span className="rounded-full bg-emerald-100 px-2.5 py-0.5 font-semibold text-emerald-700">
              {toast}
            </span>)}
        </div>
      </div>

      {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-3 py-1.5 text-xs text-red-700">
          {error}
        </div>)}

      {showLowCashWarning && (<div className="rounded-lg bg-amber-50 border border-amber-200 px-3 py-1.5 text-xs text-amber-800 flex items-center justify-between gap-2">
          <span>
            ⚠️ <strong>Low In-Hand Cash:</strong> Spending {formatINR(cashSpendAmount)} exceeds your current cash balance ({formatINR(cashBalance)}). You can still save and adjust your opening balance or log an ATM withdrawal later.
          </span>
        </div>)}

      <div className="grid grid-cols-1 md:grid-cols-12 gap-2.5 items-end">
        <div className="md:col-span-3">
          <div className="flex items-center justify-between">
            <label className="text-xs font-medium text-slate-700">Amount (₹)</label>
            <div className="flex gap-1">
              {[50, 100, 500].map((inc) => (<button key={inc} type="button" onClick={() => incrementAmount(inc)} className="rounded bg-indigo-50 px-1.5 py-0.5 text-[10px] font-semibold text-indigo-700 hover:bg-indigo-100">
                  +{inc}
                </button>))}
            </div>
          </div>
          <input ref={amountRef} type="number" step="0.01" min="0.01" value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="0.00" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-base font-bold text-slate-900 focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500"/>
        </div>

        <div className="md:col-span-2">
          <div className="flex items-center justify-between">
            <label className="text-xs font-medium text-slate-700">Date</label>
            <div className="flex gap-1">
              <button type="button" onClick={() => setTransactionDate(todayISO)} className={`rounded px-1.5 py-0.5 text-[10px] font-semibold ${transactionDate === todayISO ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-600"}`}>
                Today
              </button>
              <button type="button" onClick={() => setTransactionDate(yesterdayISO)} className={`rounded px-1.5 py-0.5 text-[10px] font-semibold ${transactionDate === yesterdayISO ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-600"}`}>
                Yest
              </button>
            </div>
          </div>
          <input type="date" required value={transactionDate} onChange={(e) => setTransactionDate(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-2 text-xs"/>
        </div>

        <div className="md:col-span-3">
          {entryType === "transfer" ? (<>
              <label className="block text-xs font-medium text-slate-700">
                Destination Account
              </label>
              <select value={destAccountId} onChange={(e) => setDestAccountId(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs">
                {accounts.map((acc) => (<option key={acc.id} value={acc.id}>
                    {acc.name} ({acc.is_credit ? `Used: ${formatINR(acc.used_amount)}` : formatINR(acc.current_balance)})
                  </option>))}
              </select>
            </>) : (<>
              <div className="flex items-center justify-between">
                <label className="text-xs font-medium text-slate-700">For What</label>
                <button type="button" onClick={() => setShowNewCat((v) => !v)} className="text-[11px] font-semibold text-indigo-600 hover:underline">
                  {showNewCat ? "Cancel" : "+ New Category"}
                </button>
              </div>
              {showNewCat ? (<div className="mt-1 flex gap-1">
                  <input type="text" value={newCatName} onChange={(e) => setNewCatName(e.target.value)} placeholder="Category name" className="flex-1 rounded-lg border border-slate-300 px-2 py-1.5 text-xs"/>
                  <button type="button" onClick={handleCreateCategory} className="rounded-lg bg-indigo-600 px-2.5 py-1.5 text-xs font-semibold text-white">
                    Add
                  </button>
                </div>) : (<div className="mt-1 space-y-1">
                  {categories.length > 8 && (<input type="text" value={categorySearch} onChange={(e) => setCategorySearch(e.target.value)} placeholder="Filter category..." className="w-full rounded border border-slate-200 px-2 py-0.5 text-[11px]"/>)}
                  <select value={categoryId} onChange={(e) => setCategoryId(e.target.value)} className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs">
                    {filteredCategories.map((c) => (<option key={c.id} value={c.id}>
                        {c.name}
                      </option>))}
                  </select>
                </div>)}
            </>)}
        </div>

        <div className="md:col-span-2">
          <div className="flex items-center justify-between">
            <label className="block text-xs font-medium text-slate-700">
              {entryType === "transfer" ? "From Account" : "Account"}
            </label>
            {entryType === "expense" && accounts.length >= 2 && (<button type="button" onClick={() => setIsSplit((v) => !v)} className="text-[11px] font-semibold text-indigo-600 hover:underline">
                {isSplit ? "Single" : "Split"}
              </button>)}
          </div>
          <select disabled={isSplit} value={paymentWay} onChange={(e) => setPaymentWay(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-2 text-xs disabled:bg-slate-100">
            {liquidAccounts.length > 0 && (<optgroup label="Bank / Wallet / Gift Card">
                {liquidAccounts.map((acc) => (<option key={acc.id} value={acc.name}>
                    {acc.name} ({formatINR(acc.current_balance)})
                  </option>))}
              </optgroup>)}
            {creditAccounts.length > 0 && (<optgroup label="Credit Card / Pay Later">
                {creditAccounts.map((acc) => (<option key={acc.id} value={acc.name}>
                    {acc.name}
                    {acc.available_credit !== null ? ` (Avail: ${formatINR(acc.available_credit)})` : ""}
                  </option>))}
              </optgroup>)}
            {accounts.length === 0 && PAYMENT_WAYS.map((w) => (<option key={w} value={w}>{w}</option>))}
            {extraCustomWays.length > 0 && (<optgroup label="Custom Payment Ways">
                {extraCustomWays.map((w) => (<option key={w.name} value={w.name}>{w.name}</option>))}
              </optgroup>)}
          </select>
        </div>

        <div className="md:col-span-2">
          <label className="block text-xs font-medium text-slate-700">Note</label>
          <input type="text" value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Optional..." className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-2 text-xs"/>
        </div>
      </div>

      {isSplit && entryType === "expense" && (<div className="grid grid-cols-1 sm:grid-cols-4 gap-2 rounded-lg border border-purple-200 bg-purple-50/50 p-2.5 text-xs">
          <div>
            <label className="block text-[11px] font-medium text-purple-900">Primary Account</label>
            <select value={splitAccount1Id} onChange={(e) => setSplitAccount1Id(e.target.value)} className="mt-0.5 w-full rounded border border-slate-300 bg-white px-2 py-1 text-xs">
              {accounts.map((acc) => (<option key={acc.id} value={acc.id}>
                  {acc.name} ({acc.is_credit ? (acc.available_credit !== null ? `Avail: ${formatINR(acc.available_credit)}` : `Used: ${formatINR(acc.used_amount)}`) : formatINR(acc.current_balance)})
                </option>))}
            </select>
          </div>
          <div>
            <label className="block text-[11px] font-medium text-purple-900">Primary Amount (₹)</label>
            <input type="number" step="0.01" min="0.01" value={splitAmount1} onChange={(e) => setSplitAmount1(e.target.value)} placeholder="e.g. 144.71" className="mt-0.5 w-full rounded border border-slate-300 bg-white px-2 py-1 text-xs"/>
          </div>
          <div>
            <label className="block text-[11px] font-medium text-purple-900">Secondary Account</label>
            <select value={splitAccount2Id} onChange={(e) => setSplitAccount2Id(e.target.value)} className="mt-0.5 w-full rounded border border-slate-300 bg-white px-2 py-1 text-xs">
              {accounts.map((acc) => (<option key={acc.id} value={acc.id}>
                  {acc.name} ({acc.is_credit ? (acc.available_credit !== null ? `Avail: ${formatINR(acc.available_credit)}` : `Used: ${formatINR(acc.used_amount)}`) : formatINR(acc.current_balance)})
                </option>))}
            </select>
          </div>
          <div>
            <label className="block text-[11px] font-medium text-purple-900">Remainder (₹)</label>
            <div className="mt-0.5 rounded border border-slate-200 bg-white px-2 py-1 font-semibold text-slate-800">
              {formatINR(Math.max(0, (Number(amount) || 0) - (Number(splitAmount1) || 0)))}
            </div>
          </div>
        </div>)}

      <div className="flex flex-wrap justify-end gap-2">
        <button type="button" disabled={saving} onClick={() => submitEntry(true)} className="rounded-lg border border-indigo-300 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 disabled:opacity-50">
          Save &amp; Add Another
        </button>
        <button type="submit" disabled={saving} className="rounded-xl bg-[#16A34A] px-4 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-50">
          {saving ? "Saving..." : "Save Entry"}
        </button>
      </div>
    </form>);

    return (<>
      {/* Desktop Sticky Quick-Add Bar */}
      <div className="hidden md:block sticky top-16 z-20 rounded-2xl bg-white/95 backdrop-blur border border-[#E5E7EB] p-4 shadow-sm">
        {formContent}
      </div>

      {/* Mobile Floating + Add Entry Button */}
      <button type="button" onClick={() => setMobileOpen(true)} className="md:hidden fixed bottom-5 right-5 z-30 rounded-full bg-indigo-600 px-4 py-3 text-xs font-bold text-white shadow-lg hover:bg-indigo-700">
        + Add Entry
      </button>

      {/* Mobile Slide-Over Drawer */}
      {mobileOpen && (<div className="md:hidden fixed inset-0 z-50 flex justify-end bg-slate-900/40">
          <div className="w-full max-w-sm bg-white h-full p-5 shadow-xl overflow-y-auto space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-base font-bold text-slate-900">Quick Add Entry</h3>
              <button type="button" onClick={() => setMobileOpen(false)} className="text-sm text-slate-400 hover:text-slate-600">
                ✕
              </button>
            </div>
            {formContent}
          </div>
        </div>)}
    </>);
}
