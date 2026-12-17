import { useState } from "react";
import DarkSidebar from "./DarkSidebar";
import TopHeader from "./TopHeader";

export default function AppShell({ activeNav, txCount, activeEmiCount, user, searchValue, darkMode, onNavigate, onAction, onSearchChange, onAddTransaction, onOpenImport, onToggleDarkMode, onLogout, children, }) {
    const [collapsed, setCollapsed] = useState(false);
    const [mobileOpen, setMobileOpen] = useState(false);

    return (<div className="min-h-screen flex bg-[#F8FAFC] dark:bg-slate-950 text-slate-900 dark:text-zinc-100">
      <DarkSidebar activeNav={activeNav} collapsed={collapsed} mobileOpen={mobileOpen} txCount={txCount} activeEmiCount={activeEmiCount} user={user} onNavigate={onNavigate} onAction={onAction} onToggleCollapse={() => setCollapsed((v) => !v)} onCloseMobile={() => setMobileOpen(false)} onLogout={onLogout}/>

      <div className="flex-1 flex flex-col min-w-0">
        <TopHeader activeNav={activeNav} searchValue={searchValue} darkMode={darkMode} activeEmiCount={activeEmiCount} user={user} onSearchChange={onSearchChange} onOpenMobileSidebar={() => setMobileOpen(true)} onAddTransaction={onAddTransaction} onOpenImport={onOpenImport} onToggleDarkMode={onToggleDarkMode} onOpenEmis={() => onNavigate("emis")}/>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto space-y-6">
          {children}
        </main>
      </div>
    </div>);
}
