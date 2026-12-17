import { useEffect, useState } from "react";
import { bulkUpdateTransactions } from "../api/expenses";

export default function BulkTagModal({ isOpen, selectedIds, selectAllMatching, filters, filteredCount, categories = [], accounts = [], initialKeyword = "", onClose, onSaved, }) {
    const [categoryId, setCategoryId] = useState("");
    const [merchantTag, setMerchantTag] = useState("");
    const [accountId, setAccountId] = useState("");
    const [noteMode, setNoteMode] = useState("");
    const [noteText, setNoteText] = useState("");
    const [saveRule, setSaveRule] = useState(false);
    const [ruleKeyword, setRuleKeyword] = useState("");
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState(null);

    useEffect(() => {
        if (!isOpen)
            return;
        setCategoryId("");
        setMerchantTag("");
        setAccountId("");
        setNoteMode("");
        setNoteText("");
        setSaveRule(false);
        setRuleKeyword(initialKeyword || filters?.search || "");
        setError(null);
    }, [isOpen, initialKeyword, filters]);

    if (!isOpen) {
        return null;
    }

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!categoryId && !merchantTag.trim() && !accountId && !noteMode) {
            setError("Choose at least one field to update.");
            return;
        }
        if (saveRule && !ruleKeyword.trim()) {
            setError("Enter a keyword to save the auto-tag rule.");
            return;
        }
        setError(null);
        setSaving(true);
        try {
            const payload = {
                transaction_ids: selectAllMatching ? [] : Array.from(selectedIds),
                apply_to_filtered: selectAllMatching,
                filters: selectAllMatching ? filters : {},
                note_mode: noteMode,
                note_text: noteText.trim(),
            };
            if (categoryId)
                payload.category_id = Number(categoryId);
            if (merchantTag.trim())
                payload.merchant_tag = merchantTag.trim();
            if (accountId)
                payload.account_id = Number(accountId);
            if (saveRule && ruleKeyword.trim())
                payload.save_rule_keyword = ruleKeyword.trim();

            await bulkUpdateTransactions(payload);
            onSaved();
            onClose();
        }
        catch (err) {
            setError(err?.response?.data?.detail || "Failed to apply bulk update.");
        }
        finally {
            setSaving(false);
        }
    };

    const countLabel = selectAllMatching ? filteredCount : selectedIds.size;

    return (<div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 px-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-5 shadow-xl space-y-4 max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-bold text-slate-900">
            Bulk Tag / Edit ({countLabel} {countLabel === 1 ? "entry" : "entries"})
          </h3>
          <button type="button" onClick={onClose} className="text-sm text-slate-400 hover:text-slate-600">
            ✕
          </button>
        </div>

        {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
            {error}
          </div>)}

        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700">
              Clean Merchant / Tag Name
            </label>
            <input type="text" maxLength={100} value={merchantTag} onChange={(e) => setMerchantTag(e.target.value)} placeholder="e.g. COCO Maradu (leave blank to keep)" className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"/>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700">
              Category (&quot;For What&quot;)
            </label>
            <select value={categoryId} onChange={(e) => setCategoryId(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm">
              <option value="">— Keep existing —</option>
              {categories.map((c) => (<option key={c.id} value={c.id}>{c.name}</option>))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700">
              Reassign Payment Account
            </label>
            <select value={accountId} onChange={(e) => setAccountId(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm">
              <option value="">— Keep existing —</option>
              {accounts.map((a) => (<option key={a.id} value={a.id}>{a.name}</option>))}
            </select>
          </div>

          <div className="grid grid-cols-3 gap-2">
            <div>
              <label className="block text-xs font-medium text-slate-700">Note Action</label>
              <select value={noteMode} onChange={(e) => setNoteMode(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2 py-2 text-xs">
                <option value="">Keep</option>
                <option value="append">Append</option>
                <option value="replace">Replace</option>
              </select>
            </div>
            <div className="col-span-2">
              <label className="block text-xs font-medium text-slate-700">Note Text</label>
              <input type="text" disabled={!noteMode} value={noteText} onChange={(e) => setNoteText(e.target.value)} placeholder="Optional note..." className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-2 text-xs disabled:bg-slate-100"/>
            </div>
          </div>

          <div className="rounded-xl border border-teal-200 bg-teal-50/50 p-3 space-y-2">
            <label className="flex items-center gap-2 text-xs font-semibold text-teal-900 cursor-pointer">
              <input type="checkbox" checked={saveRule} onChange={(e) => setSaveRule(e.target.checked)} className="rounded border-slate-300 text-teal-600"/>
              Save as auto-tag rule for future entries
            </label>
            {saveRule && (<div>
                <label className="block text-[11px] font-medium text-teal-800">
                  Match Keyword (case-insensitive)
                </label>
                <input type="text" maxLength={100} required value={ruleKeyword} onChange={(e) => setRuleKeyword(e.target.value)} placeholder="e.g. COCO MAR" className="mt-0.5 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"/>
              </div>)}
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={onClose} className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
              Cancel
            </button>
            <button type="submit" disabled={saving} className="rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
              {saving ? "Updating..." : "Apply Bulk Update"}
            </button>
          </div>
        </form>
      </div>
    </div>);
}
