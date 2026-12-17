import { useState } from "react";
import { createMerchantRule, deleteMerchantRule, updateMerchantRule } from "../api/expenses";

export default function MerchantRulesDrawer({ isOpen, rules = [], categories = [], accounts = [], onClose, onChanged, }) {
    const [keyword, setKeyword] = useState("");
    const [cleanName, setCleanName] = useState("");
    const [categoryId, setCategoryId] = useState("");
    const [accountId, setAccountId] = useState("");
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);

    if (!isOpen) {
        return null;
    }

    const handleCreate = async (e) => {
        e.preventDefault();
        if (!keyword.trim())
            return;
        setError(null);
        setSaving(true);
        try {
            await createMerchantRule({
                keyword: keyword.trim(),
                clean_merchant_name: cleanName.trim(),
                category: categoryId ? Number(categoryId) : null,
                default_account: accountId ? Number(accountId) : null,
                is_active: true,
            });
            setKeyword("");
            setCleanName("");
            setCategoryId("");
            setAccountId("");
            onChanged();
        }
        catch (err) {
            setError(err?.response?.data?.keyword?.[0] || "Failed to save rule.");
        }
        finally {
            setSaving(false);
        }
    };

    const handleToggle = async (rule) => {
        await updateMerchantRule(rule.id, { is_active: !rule.is_active });
        onChanged();
    };

    const handleDelete = async (rule) => {
        await deleteMerchantRule(rule.id);
        onChanged();
    };

    return (<div className="fixed inset-0 z-50 flex justify-end bg-slate-900/40">
      <div className="w-full max-w-md bg-white h-full p-5 shadow-xl overflow-y-auto space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-900">Manage Auto-Tag Rules</h3>
            <p className="text-xs text-slate-500">
              Automatically tag Quick-Entry and imported statement rows
            </p>
          </div>
          <button type="button" onClick={onClose} className="text-sm text-slate-400 hover:text-slate-600">
            ✕
          </button>
        </div>

        {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
            {error}
          </div>)}

        <form onSubmit={handleCreate} className="rounded-xl border border-slate-200 bg-slate-50 p-3 space-y-2.5">
          <p className="text-xs font-semibold text-slate-800">+ New Auto-Tag Rule</p>
          <div className="grid grid-cols-2 gap-2">
            <input type="text" required value={keyword} onChange={(e) => setKeyword(e.target.value)} placeholder="Keyword (e.g. COCO MAR)" className="rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"/>
            <input type="text" value={cleanName} onChange={(e) => setCleanName(e.target.value)} placeholder="Merchant Tag (COCO Maradu)" className="rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"/>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <select value={categoryId} onChange={(e) => setCategoryId(e.target.value)} className="rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-xs">
              <option value="">Category (Optional)</option>
              {categories.map((c) => (<option key={c.id} value={c.id}>{c.name}</option>))}
            </select>
            <select value={accountId} onChange={(e) => setAccountId(e.target.value)} className="rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-xs">
              <option value="">Account (Optional)</option>
              {accounts.map((a) => (<option key={a.id} value={a.id}>{a.name}</option>))}
            </select>
          </div>
          <div className="flex justify-end">
            <button type="submit" disabled={saving} className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
              {saving ? "Saving..." : "Add Rule"}
            </button>
          </div>
        </form>

        <div className="space-y-2">
          {rules.length === 0 ? (<p className="text-xs text-slate-400 text-center py-6">
              No auto-tag rules saved yet.
            </p>) : (rules.map((rule) => (<div key={rule.id} className="rounded-xl border border-slate-200 p-3 flex items-start justify-between gap-2">
                <div className="space-y-0.5 text-xs">
                  <div className="flex items-center gap-1.5">
                    <span className="font-mono font-semibold text-slate-900 bg-slate-100 px-1.5 py-0.5 rounded">
                      {rule.keyword}
                    </span>
                    <span className="text-slate-400">→</span>
                    <span className="font-semibold text-teal-700">
                      {rule.clean_merchant_name || "—"}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-500">
                    {rule.category_name ? `Category: ${rule.category_name}` : "No category"}
                    {rule.default_account_name ? ` · Account: ${rule.default_account_name}` : ""}
                  </p>
                </div>
                <div className="flex items-center gap-2 text-[11px] shrink-0">
                  <button type="button" onClick={() => handleToggle(rule)} className={`rounded px-1.5 py-0.5 font-medium ${rule.is_active ? "bg-emerald-50 text-emerald-700" : "bg-slate-100 text-slate-500"}`}>
                    {rule.is_active ? "Active" : "Paused"}
                  </button>
                  <button type="button" onClick={() => handleDelete(rule)} className="text-rose-600 hover:underline">
                    Delete
                  </button>
                </div>
              </div>)))}
        </div>
      </div>
    </div>);
}
