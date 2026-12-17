function NavIcon({ name, className = "w-4 h-4 shrink-0" }) {
    const props = { className, fill: "none", viewBox: "0 0 24 24", stroke: "currentColor", strokeWidth: 1.8 };
    switch (name) {
        case "dashboard":
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8V11h-8v10zm0-18v6h8V3h-8z"/></svg>);
        case "accounts":
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z"/></svg>);
        case "transactions":
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg>);
        case "transfers":
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M7 16V4m0 0L3 8m4-4l4 4m6 0v12m0 0l4-4m-4 4l-4-4"/></svg>);
        case "emis":
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/></svg>);
        case "rules":
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M7 7h.01M7 3h5a1.99 1.99 0 011.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"/></svg>);
        case "analytics":
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z"/></svg>);
        case "reports":
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M11 3.055A9.001 9.001 0 1020.945 13H11V3.055z"/><path strokeLinecap="round" strokeLinejoin="round" d="M20.488 9H15V3.512A9.025 9.025 0 0120.488 9z"/></svg>);
        case "import":
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/></svg>);
        default:
            return (<svg {...props}><path strokeLinecap="round" strokeLinejoin="round" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/><path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/></svg>);
    }
}

export default function DarkSidebar({ activeNav, collapsed, mobileOpen, txCount = 0, activeEmiCount = 0, user, onNavigate, onAction, onToggleCollapse, onCloseMobile, onLogout, }) {
    const sections = [
        {
            title: "OVERVIEW",
            items: [
                { id: "dashboard", label: "Dashboard", icon: "dashboard" },
                { id: "accounts", label: "Accounts & Cards", icon: "accounts" },
                { id: "transactions", label: "Transactions", icon: "transactions", badge: txCount > 0 ? txCount : null },
            ],
        },
        {
            title: "ACTIVITY",
            items: [
                { id: "transfers", label: "Transfers & Splits", icon: "transfers" },
                { id: "emis", label: "Active EMIs", icon: "emis", badge: activeEmiCount > 0 ? activeEmiCount : null },
                { id: "action:rules", label: "Auto-Tag Rules", icon: "rules" },
            ],
        },
        {
            title: "INSIGHTS",
            items: [
                { id: "analytics", label: "Analytics", icon: "analytics" },
                { id: "reports", label: "Charts & Reports", icon: "reports", target: "analytics" },
            ],
        },
        {
            title: "SYSTEM",
            items: [
                { id: "action:import", label: "Import Statement", icon: "import" },
                { id: "action:theme", label: "Settings", icon: "settings" },
            ],
        },
    ];

    const initials = (user?.username || "U").slice(0, 2).toUpperCase();

    const handleItemClick = (item) => {
        if (item.id.startsWith("action:")) {
            onAction(item.id.replace("action:", ""));
        }
        else {
            onNavigate(item.target || item.id);
        }
        onCloseMobile();
    };

    const sidebarInner = (<div className="flex h-full flex-col bg-[#0B0D0E] text-zinc-300 border-r border-[#1F2429]">
      <div className="flex h-16 items-center justify-between px-4 border-b border-[#1F2429]">
        <div className="flex items-center gap-2.5 overflow-hidden">
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-emerald-500/20 border border-emerald-500/30 text-[#22C55E] font-bold text-sm">
            ₹
          </div>
          {!collapsed && (<div className="truncate">
              <p className="text-sm font-bold text-white tracking-tight">VaultLedger</p>
              <p className="text-[10px] text-zinc-500">Personal Finance</p>
            </div>)}
        </div>
        <button type="button" onClick={onToggleCollapse} className="hidden md:inline-flex rounded-lg p-1.5 text-zinc-400 hover:bg-[#1A1D21] hover:text-white" title={collapsed ? "Expand sidebar" : "Collapse sidebar"}>
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d={collapsed ? "M13 5l7 7-7 7M5 5l7 7-7 7" : "M11 19l-7-7 7-7m8 14l-7-7 7-7"}/>
          </svg>
        </button>
        <button type="button" onClick={onCloseMobile} className="md:hidden rounded-lg p-1.5 text-zinc-400 hover:text-white">
          ✕
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-5">
        {sections.map((sec) => (<div key={sec.title} className="space-y-1">
            {!collapsed && (<p className="px-2.5 pb-1 text-[10px] font-semibold uppercase tracking-wider text-zinc-500">
                {sec.title}
              </p>)}
            {sec.items.map((item) => {
                const isActive = !item.id.startsWith("action:") && (activeNav === item.id || (item.target && activeNav === item.target && item.id === "analytics"));
                return (<button key={item.id} type="button" onClick={() => handleItemClick(item)} title={collapsed ? item.label : undefined} className={`w-full flex items-center justify-between gap-2.5 rounded-xl px-3 py-2 text-xs font-medium transition-colors ${isActive
                        ? "bg-emerald-500/15 text-[#22C55E] border border-emerald-500/20"
                        : "text-zinc-400 hover:bg-[#111315] hover:text-zinc-100 border border-transparent"}`}>
                  <span className="flex items-center gap-2.5 min-w-0">
                    <NavIcon name={item.icon} className={`w-4 h-4 shrink-0 ${isActive ? "text-[#22C55E]" : "text-zinc-400"}`}/>
                    {!collapsed && <span className="truncate">{item.label}</span>}
                  </span>
                  {!collapsed && item.badge !== null && item.badge !== undefined && (<span className={`rounded-full px-2 py-0.5 text-[10px] font-semibold tabular-nums ${isActive
                            ? "bg-emerald-500/25 text-[#22C55E]"
                            : "bg-[#1A1D21] text-zinc-400"}`}>
                      {item.badge}
                    </span>)}
                </button>);
            })}
          </div>))}
      </nav>

      <div className="border-t border-[#1F2429] p-3">
        <div className="flex items-center justify-between gap-2 rounded-xl bg-[#111315] px-2.5 py-2">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-emerald-600/25 text-[#22C55E] text-xs font-bold">
              {initials}
            </div>
            {!collapsed && (<div className="min-w-0">
                <p className="truncate text-xs font-semibold text-white">{user?.username || "User"}</p>
                <p className="truncate text-[10px] text-zinc-500">INR (₹) Ledger</p>
              </div>)}
          </div>
          {!collapsed && (<button type="button" onClick={onLogout} className="rounded-lg px-2 py-1 text-[11px] font-medium text-zinc-400 hover:bg-[#1A1D21] hover:text-rose-400">
              Logout
            </button>)}
        </div>
      </div>
    </div>);

    return (<>
      <aside className={`hidden md:block shrink-0 transition-all duration-200 ${collapsed ? "w-20" : "w-64"}`}>
        <div className="sticky top-0 h-screen">{sidebarInner}</div>
      </aside>

      {mobileOpen && (<div className="md:hidden fixed inset-0 z-50 flex">
          <div className="fixed inset-0 bg-black/60" onClick={onCloseMobile}/>
          <div className="relative z-10 w-64 max-w-[80vw] h-full">{sidebarInner}</div>
        </div>)}
    </>);
}
