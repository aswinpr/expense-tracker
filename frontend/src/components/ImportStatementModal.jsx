import { useState } from "react";
import { commitWorkbookImport, previewWorkbookImport } from "../api/expenses";
import { formatINR } from "../utils/currency";

export default function ImportStatementModal({ isOpen, onClose, onCommitted }) {
    const [file, setFile] = useState(null);
    const [preview, setPreview] = useState(null);
    const [rows, setRows] = useState([]);
    const [emiPlans, setEmiPlans] = useState([]);
    const [loading, setLoading] = useState(false);
    const [committing, setCommitting] = useState(false);
    const [error, setError] = useState(null);

    if (!isOpen) {
        return null;
    }

    const handleFileSelect = async (selectedFile) => {
        if (!selectedFile)
            return;
        setFile(selectedFile);
        setError(null);
        setLoading(true);
        try {
            const data = await previewWorkbookImport(selectedFile);
            setPreview(data);
            setRows(data.rows || []);
            setEmiPlans(data.emi_plans || []);
        }
        catch (err) {
            setError(err?.response?.data?.detail || "Failed to parse statement file.");
            setPreview(null);
        }
        finally {
            setLoading(false);
        }
    };

    const toggleSkip = (rowId) => {
        setRows((prev) => prev.map((r) => (r.row_id === rowId ? { ...r, skip: !r.skip } : r)));
    };

    const handleCommit = async () => {
        setError(null);
        setCommitting(true);
        try {
            await commitWorkbookImport({ rows, emi_plans: emiPlans });
            onCommitted();
            setFile(null);
            setPreview(null);
            setRows([]);
            setEmiPlans([]);
            onClose();
        }
        catch (err) {
            setError(err?.response?.data?.detail || "Failed to commit imported rows.");
        }
        finally {
            setCommitting(false);
        }
    };

    const activeCount = rows.filter((r) => !r.skip).length;

    return (<div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 px-4">
      <div className="w-full max-w-4xl rounded-2xl bg-white p-5 shadow-xl space-y-4 max-h-[90vh] flex flex-col">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              Import Statement (.xlsx / .csv)
            </h3>
            <p className="text-xs text-slate-500">
              Supports multi-sheet workbooks (All_Transactions, amazon, icici credit card) with transfer &amp; duplicate detection
            </p>
          </div>
          <button type="button" onClick={onClose} className="text-sm text-slate-400 hover:text-slate-600">
            ✕
          </button>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <input type="file" accept=".xlsx,.csv" onChange={(e) => handleFileSelect(e.target.files?.[0])} className="text-xs text-slate-600 file:mr-3 file:rounded-lg file:border-0 file:bg-indigo-50 file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-indigo-700 hover:file:bg-indigo-100"/>
          {loading && <span className="text-xs text-indigo-600 font-medium">Parsing workbook...</span>}
          {file && !loading && <span className="text-xs text-slate-500">{file.name}</span>}
        </div>

        {error && (<div className="rounded-lg bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
            {error}
          </div>)}

        {preview && (<>
            <div className="flex flex-wrap gap-2 text-xs">
              <span className="rounded-md bg-slate-100 px-2.5 py-1 font-medium text-slate-700">
                Sheets: {preview.sheets_detected.join(", ")}
              </span>
              <span className="rounded-md bg-emerald-50 px-2.5 py-1 font-semibold text-emerald-700">
                Ready to Import: {activeCount}
              </span>
              <span className="rounded-md bg-sky-50 px-2.5 py-1 font-medium text-sky-700">
                Transfers: {preview.summary.transfer_rows}
              </span>
              <span className="rounded-md bg-amber-50 px-2.5 py-1 font-medium text-amber-800">
                Duplicates/Skipped: {preview.summary.duplicate_rows}
              </span>
              <span className="rounded-md bg-slate-100 px-2.5 py-1 text-slate-600">
                ₹0.00 Ignored: {preview.summary.ignored_zero_rows}
              </span>
              {emiPlans.length > 0 && (<span className="rounded-md bg-indigo-50 px-2.5 py-1 font-semibold text-indigo-700">
                  EMI Plans Detected: {emiPlans.length}
                </span>)}
            </div>

            <div className="flex-1 overflow-auto border border-slate-200 rounded-xl">
              <table className="min-w-full text-left text-xs">
                <thead className="bg-slate-50 sticky top-0 border-b border-slate-200 text-slate-600">
                  <tr>
                    <th className="px-3 py-2">Import</th>
                    <th className="px-3 py-2">Date</th>
                    <th className="px-3 py-2">Sheet</th>
                    <th className="px-3 py-2">Description</th>
                    <th className="px-3 py-2">Type / Account</th>
                    <th className="px-3 py-2 text-right">Amount</th>
                    <th className="px-3 py-2">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {rows.map((r) => (<tr key={r.row_id} className={r.skip ? "bg-slate-50/70 opacity-60" : ""}>
                      <td className="px-3 py-2">
                        <input type="checkbox" checked={!r.skip} onChange={() => toggleSkip(r.row_id)} className="rounded border-slate-300 text-indigo-600"/>
                      </td>
                      <td className="px-3 py-2 whitespace-nowrap">{r.transaction_date}</td>
                      <td className="px-3 py-2 whitespace-nowrap text-slate-500">{r.sheet}</td>
                      <td className="px-3 py-2 max-w-xs truncate" title={r.description}>
                        {r.description}
                      </td>
                      <td className="px-3 py-2 whitespace-nowrap">
                        {r.entry_type === "transfer" ? (<span className="rounded bg-sky-50 px-1.5 py-0.5 text-[10px] font-semibold text-sky-700">
                            Transfer: {r.source_account} → {r.destination_account}
                          </span>) : (<span className="text-slate-700">
                            {r.payment_way} ({r.category_name})
                          </span>)}
                      </td>
                      <td className="px-3 py-2 text-right font-semibold whitespace-nowrap">
                        {formatINR(r.amount)}
                      </td>
                      <td className="px-3 py-2 whitespace-nowrap">
                        {r.is_duplicate || r.already_imported ? (<span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-medium text-amber-800">
                            {r.duplicate_reason || "Duplicate"}
                          </span>) : r.splits?.length > 0 ? (<span className="rounded bg-purple-100 px-1.5 py-0.5 text-[10px] font-medium text-purple-800">
                            Split ({r.splits.length})
                          </span>) : (<span className="rounded bg-emerald-50 px-1.5 py-0.5 text-[10px] font-medium text-emerald-700">
                            New
                          </span>)}
                      </td>
                    </tr>))}
                </tbody>
              </table>
            </div>
          </>)}

        <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
          <button type="button" onClick={onClose} className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50">
            Cancel
          </button>
          {preview && (<button type="button" disabled={committing || (activeCount === 0 && emiPlans.length === 0)} onClick={handleCommit} className="rounded-lg bg-indigo-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
              {committing ? "Importing..." : `Commit Import (${activeCount} rows)`}
            </button>)}
        </div>
      </div>
    </div>);
}
