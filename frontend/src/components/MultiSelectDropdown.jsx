import { useEffect, useRef, useState } from "react";

export default function MultiSelectDropdown({ label, options = [], selectedValues = [], onChange, searchable = false, placeholder = "All", }) {
    const [open, setOpen] = useState(false);
    const [query, setQuery] = useState("");
    const containerRef = useRef(null);

    useEffect(() => {
        const handleOutside = (e) => {
            if (containerRef.current && !containerRef.current.contains(e.target)) {
                setOpen(false);
            }
        };
        document.addEventListener("mousedown", handleOutside);
        return () => document.removeEventListener("mousedown", handleOutside);
    }, []);

    const filteredOptions = searchable && query.trim()
        ? options.filter((opt) => opt.label.toLowerCase().includes(query.trim().toLowerCase()))
        : options;

    const toggleValue = (val) => {
        const strVal = String(val);
        if (selectedValues.includes(strVal)) {
            onChange(selectedValues.filter((v) => v !== strVal));
        }
        else {
            onChange([...selectedValues, strVal]);
        }
    };

    const buttonText = selectedValues.length === 0
        ? placeholder
        : selectedValues.length === 1
            ? options.find((o) => String(o.value) === selectedValues[0])?.label || "1 selected"
            : `${selectedValues.length} selected`;

    return (<div ref={containerRef} className="relative">
      <label className="block text-xs font-medium text-slate-600">{label}</label>
      <button type="button" onClick={() => setOpen((v) => !v)} className="mt-1 flex w-full items-center justify-between rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-left text-sm text-slate-700 hover:border-slate-400">
        <span className="truncate">{buttonText}</span>
        <span className="ml-2 flex items-center gap-1 shrink-0">
          {selectedValues.length > 0 && (<span className="rounded-full bg-indigo-100 px-1.5 py-0.5 text-[10px] font-semibold text-indigo-700">
              {selectedValues.length}
            </span>)}
          <span className="text-xs text-slate-400">▾</span>
        </span>
      </button>

      {open && (<div className="absolute left-0 z-40 mt-1 w-64 rounded-xl border border-slate-200 bg-white p-2 shadow-lg">
          {searchable && (<input type="text" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={`Search ${label.toLowerCase()}...`} className="mb-2 w-full rounded-lg border border-slate-200 px-2.5 py-1 text-xs focus:border-indigo-500 focus:outline-none"/>)}
          <div className="max-h-48 overflow-y-auto space-y-0.5">
            {filteredOptions.length === 0 ? (<p className="px-2 py-2 text-xs text-slate-400">No matches</p>) : (filteredOptions.map((opt) => {
                const checked = selectedValues.includes(String(opt.value));
                return (<label key={opt.value} className="flex cursor-pointer items-center gap-2 rounded-md px-2 py-1.5 text-xs hover:bg-slate-50">
                    <input type="checkbox" checked={checked} onChange={() => toggleValue(opt.value)} className="rounded border-slate-300 text-indigo-600"/>
                    <span className="flex-1 truncate text-slate-700">{opt.label}</span>
                  </label>);
            }))}
          </div>
          {selectedValues.length > 0 && (<div className="mt-2 border-t border-slate-100 pt-1.5 flex justify-end">
              <button type="button" onClick={() => onChange([])} className="text-[11px] font-medium text-indigo-600 hover:underline">
                Clear selection
              </button>
            </div>)}
        </div>)}
    </div>);
}
