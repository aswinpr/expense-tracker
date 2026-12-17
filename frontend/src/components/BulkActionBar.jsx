export default function BulkActionBar({ selectedCount, selectAllMatching, filteredCount, onOpenBulkTag, onBulkDelete, onClearSelection, }) {
    if (selectedCount === 0 && !selectAllMatching) {
        return null;
    }

    const displayCount = selectAllMatching ? filteredCount : selectedCount;

    return (<div className="fixed bottom-4 left-1/2 -translate-x-1/2 z-40 w-[94%] max-w-2xl rounded-2xl bg-slate-900 text-white px-4 py-3 shadow-2xl flex flex-wrap items-center justify-between gap-3">
      <div className="flex items-center gap-2 text-xs">
        <span className="rounded-full bg-indigo-500 px-2.5 py-0.5 font-bold">
          {displayCount}
        </span>
        <span className="font-medium">
          {selectAllMatching ? "all matching entries selected" : "selected"}
        </span>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <button type="button" onClick={onOpenBulkTag} className="rounded-lg bg-indigo-500 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-400">
          Bulk Tag / Edit
        </button>
        <button type="button" onClick={onBulkDelete} className="rounded-lg bg-rose-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-rose-500">
          Bulk Delete
        </button>
        <button type="button" onClick={onClearSelection} className="rounded-lg border border-slate-600 px-2.5 py-1.5 text-xs text-slate-300 hover:bg-slate-800">
          Clear
        </button>
      </div>
    </div>);
}
