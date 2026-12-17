import { useEffect, useRef } from "react";

const PAGE_TITLES = {
    dashboard: "Financial Overview",
    accounts: "Accounts & Credit Limits",
    transactions: "Transactions Ledger",
    transfers: "Transfers & Split Payments",
    emis: "Active EMI Plans",
    analytics: "Analytics & Reports",
};

export default function TopHeader({ activeNav, searchValue, darkMode, activeEmiCount = 0, user, onSearchChange, onOpenMobileSidebar, onAddTransaction, onOpenImport, onToggleDarkMode, onOpenEmis, }) {
    const searchRef = useRef(null);

    useEffect(() => {
        const handleKey = (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
                e.preventDefault();
                searchRef.current?.focus();
            }
        };
        window.addEventListener("keydown", handleKey);
        return () => window.removeEventListener("keydown", handleKey);
    }, []);

    const initials = (user?.username || "U").slice(0, 2).toUpperCase();

    return (<header className="sticky top-0 z-30 bg-white/95 dark:bg-[#111315]/95 backdrop-blur border-b border-[#E5E7EB] dark:border-[#1F2429]">
      <div className="flex flex-wrap items-center justify-between gap-3 px-4 sm:px-6 py-3">
        <div className="flex items-center gap-3">
          <button type="button" onClick={onOpenMobileSidebar} aria-label="Open menu" className="md:hidden rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] p-2 text-slate-600 dark:text-zinc-300 hover:bg-slate-50">
            <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16"/>
            </svg>
          </button>
          <div>
            <h1 className="text-base sm:text-lg font-bold text-slate-900 dark:text-white tracking-tight">
              {PAGE_TITLES[activeNav] || "Dashboard"}
            </h1>
          </div>
        </div>

        <div className="flex flex-1 max-w-md items-center">
          <div className="relative w-full">
            <svg className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
            </svg>
            <input ref={searchRef} type="text" value={searchValue} onChange={(e) => onSearchChange(e.target.value)} placeholder="Search merchants, notes, accounts..." className="w-full rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] bg-[#F8FAFC] dark:bg-[#0B0D0E] pl-9 pr-14 py-1.5 text-xs text-slate-800 dark:text-zinc-200 placeholder:text-slate-400 focus:border-[#16A34A] focus:bg-white focus:outline-none"/>
            <kbd className="pointer-events-none hidden sm:inline-block absolute right-2.5 top-1/2 -translate-y-1/2 rounded border border-slate-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 px-1.5 py-0.5 text-[10px] font-medium text-slate-400">
              ⌘K
            </kbd>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button type="button" onClick={onOpenImport} className="hidden sm:inline-flex items-center gap-1.5 rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] bg-white dark:bg-[#111315] px-3 py-1.5 text-xs font-semibold text-slate-700 dark:text-zinc-200 hover:bg-slate-50">
            + Import
          </button>
          <button type="button" onClick={onAddTransaction} className="inline-flex items-center gap-1.5 rounded-xl bg-[#16A34A] hover:bg-emerald-700 px-3.5 py-1.5 text-xs font-semibold text-white shadow-sm transition-colors">
            + Add Transaction
          </button>
          <button type="button" onClick={onToggleDarkMode} title="Toggle theme" className="rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] p-2 text-slate-600 dark:text-zinc-300 hover:bg-slate-50 dark:hover:bg-[#1A1D21]">
            {darkMode ? "☀️" : "🌙"}
          </button>
          <button type="button" onClick={onOpenEmis} title="Active EMIs" className="relative rounded-xl border border-[#E5E7EB] dark:border-[#1F2429] p-2 text-slate-600 dark:text-zinc-300 hover:bg-slate-50 dark:hover:bg-[#1A1D21]">
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.8}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"/>
            </svg>
            {activeEmiCount > 0 && (<span className="absolute -top-1 -right-1 flex h-4 w-4 items-center justify-center rounded-full bg-[#16A34A] text-[9px] font-bold text-white">
                {activeEmiCount}
              </span>)}
          </button>
          <div className="hidden sm:flex h-8 w-8 items-center justify-center rounded-full bg-emerald-100 dark:bg-emerald-900/40 text-[#16A34A] dark:text-[#22C55E] text-xs font-bold">
            {initials}
          </div>
        </div>
      </div>
    </header>);
}
