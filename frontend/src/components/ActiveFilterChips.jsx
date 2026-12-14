export default function ActiveFilterChips({ chips = [], onClearAll }) {
    if (!chips || chips.length === 0) {
        return null;
    }

    return (<div className="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-100">
      <span className="text-[11px] font-medium text-slate-500">Active:</span>
      {chips.map((chip) => (<span key={chip.key} className="inline-flex items-center gap-1 rounded-full bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 text-xs font-medium text-indigo-800">
          <span>{chip.label}</span>
          <button type="button" onClick={chip.onRemove} aria-label={`Remove ${chip.label}`} className="ml-0.5 rounded-full px-1 text-indigo-500 hover:bg-indigo-100 hover:text-indigo-900">
            ×
          </button>
        </span>))}
      <button type="button" onClick={onClearAll} className="ml-auto text-xs font-semibold text-rose-600 hover:underline">
        Clear All Filters
      </button>
    </div>);
}
