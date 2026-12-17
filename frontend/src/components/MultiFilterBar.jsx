import { useEffect, useMemo, useState } from "react";
import { PAYMENT_WAYS } from "../api/expenses";
import { formatINR } from "../utils/currency";
import ActiveFilterChips from "./ActiveFilterChips";
import MultiSelectDropdown from "./MultiSelectDropdown";

function toISO(d) {
    const yyyy = d.getFullYear();
    const mm = String(d.getMonth() + 1).padStart(2, "0");
    const dd = String(d.getDate()).padStart(2, "0");
    return `${yyyy}-${mm}-${dd}`;
}

function getPresetRange(preset) {
    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    if (preset === "today") {
        const s = toISO(today);
        return { start_date: s, end_date: s };
    }
    if (preset === "yesterday") {
        const y = new Date(today);
        y.setDate(y.getDate() - 1);
        const s = toISO(y);
        return { start_date: s, end_date: s };
    }
    if (preset === "last_7") {
        const start = new Date(today);
        start.setDate(start.getDate() - 6);
        return { start_date: toISO(start), end_date: toISO(today) };
    }
    if (preset === "this_month") {
        const start = new Date(today.getFullYear(), today.getMonth(), 1);
        return { start_date: toISO(start), end_date: toISO(today) };
    }
    if (preset === "last_month") {
        const start = new Date(today.getFullYear(), today.getMonth() - 1, 1);
        const end = new Date(today.getFullYear(), today.getMonth(), 0);
        return { start_date: toISO(start), end_date: toISO(end) };
    }
    if (preset === "this_year") {
        const start = new Date(today.getFullYear(), 0, 1);
        return { start_date: toISO(start), end_date: toISO(today) };
    }
    return { start_date: "", end_date: "" };
}

const DATE_PRESETS = [
    { id: "today", label: "Today" },
    { id: "yesterday", label: "Yesterday" },
    { id: "last_7", label: "Last 7 Days" },
    { id: "this_month", label: "This Month" },
    { id: "last_month", label: "Last Month" },
    { id: "this_year", label: "This Year" },
];

const ENTRY_TYPES = [
    { id: "", label: "All" },
    { id: "expense", label: "Expense" },
    { id: "income", label: "Income" },
    { id: "emi", label: "EMI" },
];

export default function MultiFilterBar({ filters, categories = [], paymentWays = [], filteredTotals, onChange, onClear, }) {
    const [searchDraft, setSearchDraft] = useState(filters.search || "");
    const [mobileOpen, setMobileOpen] = useState(false);

    useEffect(() => {
        setSearchDraft(filters.search || "");
    }, [filters.search]);

    useEffect(() => {
        const timer = setTimeout(() => {
            if ((filters.search || "") !== searchDraft.trim()) {
                onChange({ ...filters, search: searchDraft.trim() });
            }
        }, 300);
        return () => clearTimeout(timer);
    }, [searchDraft]);

    const selectedWays = useMemo(() => (filters.payment_ways ? filters.payment_ways.split(",").filter(Boolean) : []), [filters.payment_ways]);
    const selectedCats = useMemo(() => (filters.categories ? filters.categories.split(",").filter(Boolean) : []), [filters.categories]);

    const wayOptions = useMemo(() => {
        const base = paymentWays.length > 0
            ? paymentWays.map((w) => (typeof w === "string" ? w : w.name))
            : PAYMENT_WAYS;
        return base.map((name) => ({ value: name, label: name }));
    }, [paymentWays]);

    const categoryOptions = useMemo(() => categories.map((c) => ({ value: String(c.id), label: c.name })), [categories]);

    const amountRangeInvalid = filters.min_amount &&
        filters.max_amount &&
        Number(filters.min_amount) > Number(filters.max_amount);

    const chips = useMemo(() => {
        const list = [];
        selectedWays.forEach((way) => {
            list.push({
                key: `way:${way}`,
                label: `Account: ${way}`,
                onRemove: () => {
                    const next = selectedWays.filter((w) => w !== way);
                    onChange({ ...filters, payment_ways: next.join(",") });
                },
            });
        });
        if (selectedCats.length > 0) {
            const catNames = selectedCats
                .map((id) => categories.find((c) => String(c.id) === id)?.name || id)
                .join(", ");
            list.push({
                key: "categories",
                label: `Category: ${catNames}`,
                onRemove: () => onChange({ ...filters, categories: "" }),
            });
        }
        if (filters.entry_type) {
            list.push({
                key: "entry_type",
                label: `Type: ${filters.entry_type.toUpperCase()}`,
                onRemove: () => onChange({ ...filters, entry_type: "" }),
            });
        }
        if (filters.start_date || filters.end_date) {
            list.push({
                key: "date_range",
                label: `Date: ${filters.start_date || "…"} → ${filters.end_date || "…"}`,
                onRemove: () => onChange({ ...filters, start_date: "", end_date: "" }),
            });
        }
        if (filters.min_amount) {
            list.push({
                key: "min_amount",
                label: `Min: ₹${filters.min_amount}`,
                onRemove: () => onChange({ ...filters, min_amount: "" }),
            });
        }
        if (filters.max_amount) {
            list.push({
                key: "max_amount",
                label: `Max: ₹${filters.max_amount}`,
                onRemove: () => onChange({ ...filters, max_amount: "" }),
            });
        }
        if (filters.search) {
            list.push({
                key: "search",
                label: `Search: "${filters.search}"`,
                onRemove: () => {
                    setSearchDraft("");
                    onChange({ ...filters, search: "" });
                },
            });
        }
        return list;
    }, [filters, selectedWays, selectedCats, categories, onChange]);

    return (<div className="rounded-2xl bg-white border border-[#E5E7EB] p-4 shadow-sm space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <h3 className="text-sm font-semibold text-slate-800">Multi-Filter</h3>
          <button type="button" onClick={() => setMobileOpen((v) => !v)} className="md:hidden rounded-lg border border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-700">
            {mobileOpen ? "Hide Filters" : `Filters${chips.length > 0 ? ` (${chips.length})` : ""}`}
          </button>
        </div>

        {filteredTotals && (<div className="flex flex-wrap items-center gap-3 text-xs">
            <span className="rounded-md bg-slate-100 px-2 py-0.5 font-semibold text-slate-700">
              {filteredTotals.count} entries
            </span>
            <span className="font-medium text-emerald-600">
              In: {formatINR(filteredTotals.total_inflows)}
            </span>
            <span className="font-medium text-rose-600">
              Out: {formatINR(filteredTotals.total_outflows)}
            </span>
            <span className="font-semibold text-slate-900">
              Net: {formatINR(filteredTotals.net_balance)}
            </span>
          </div>)}
      </div>

      <div className={`${mobileOpen ? "block" : "hidden"} md:block space-y-3`}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap gap-1.5">
            {DATE_PRESETS.map((p) => {
            const r = getPresetRange(p.id);
            const active = filters.start_date === r.start_date && filters.end_date === r.end_date;
            return (<button key={p.id} type="button" onClick={() => onChange({ ...filters, ...r })} className={`rounded-full border px-2.5 py-1 text-[11px] font-medium ${active
                    ? "border-indigo-600 bg-indigo-50 text-indigo-700"
                    : "border-slate-200 bg-slate-50 text-slate-600 hover:bg-slate-100"}`}>
                  {p.label}
                </button>);
        })}
          </div>

          <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-0.5 text-xs">
            {ENTRY_TYPES.map((t) => (<button key={t.id || "all"} type="button" onClick={() => onChange({ ...filters, entry_type: t.id })} className={`rounded-md px-2.5 py-1 font-medium ${(filters.entry_type || "") === t.id
                ? "bg-indigo-600 text-white"
                : "text-slate-600 hover:text-slate-900"}`}>
                {t.label}
              </button>))}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3">
          <MultiSelectDropdown label="Payment Accounts" options={wayOptions} selectedValues={selectedWays} onChange={(vals) => onChange({ ...filters, payment_ways: vals.join(",") })} placeholder="All Accounts"/>

          <MultiSelectDropdown label="For What" options={categoryOptions} selectedValues={selectedCats} onChange={(vals) => onChange({ ...filters, categories: vals.join(",") })} searchable placeholder="All Categories"/>

          <div>
            <label className="block text-xs font-medium text-slate-600">From Date</label>
            <input type="date" value={filters.start_date || ""} onChange={(e) => onChange({ ...filters, start_date: e.target.value })} className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm"/>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-600">To Date</label>
            <input type="date" value={filters.end_date || ""} onChange={(e) => onChange({ ...filters, end_date: e.target.value })} className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm"/>
          </div>

          <div className="grid grid-cols-2 gap-1.5">
            <div>
              <label className="block text-xs font-medium text-slate-600">Min ₹</label>
              <input type="number" min="0" step="0.01" value={filters.min_amount || ""} onChange={(e) => onChange({ ...filters, min_amount: e.target.value })} placeholder="0" className="mt-1 w-full rounded-lg border border-slate-300 px-2 py-1.5 text-sm"/>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-600">Max ₹</label>
              <input type="number" min="0" step="0.01" value={filters.max_amount || ""} onChange={(e) => onChange({ ...filters, max_amount: e.target.value })} placeholder="Any" className="mt-1 w-full rounded-lg border border-slate-300 px-2 py-1.5 text-sm"/>
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-600">Search</label>
            <input type="text" value={searchDraft} onChange={(e) => setSearchDraft(e.target.value)} placeholder="Notes, category, account..." className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm"/>
          </div>
        </div>

        {amountRangeInvalid && (<p className="text-xs text-rose-600">
            Min ₹ cannot be greater than Max ₹.
          </p>)}
      </div>

      <ActiveFilterChips chips={chips} onClearAll={() => {
            setSearchDraft("");
            onClear();
        }}/>
    </div>);
}
