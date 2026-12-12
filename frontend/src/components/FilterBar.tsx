import {
  Category,
  PAYMENT_WAYS,
  TransactionFilters,
} from "../api/expenses";

interface FilterBarProps {
  filters: TransactionFilters;
  categories: Category[];
  availableYears: number[];
  onChange: (next: TransactionFilters) => void;
  onClear: () => void;
}

const MONTHS = [
  { value: "1", label: "January" },
  { value: "2", label: "February" },
  { value: "3", label: "March" },
  { value: "4", label: "April" },
  { value: "5", label: "May" },
  { value: "6", label: "June" },
  { value: "7", label: "July" },
  { value: "8", label: "August" },
  { value: "9", label: "September" },
  { value: "10", label: "October" },
  { value: "11", label: "November" },
  { value: "12", label: "December" },
];

export default function FilterBar({
  filters,
  categories,
  availableYears,
  onChange,
  onClear,
}: FilterBarProps) {
  const update = (key: keyof TransactionFilters, value: string) => {
    onChange({ ...filters, [key]: value });
  };

  return (
    <div className="rounded-xl bg-white border border-slate-200 p-4 shadow-sm space-y-3">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-800">Filters</h3>
        <button
          type="button"
          onClick={onClear}
          className="text-xs font-medium text-indigo-600 hover:underline"
        >
          Clear Filters
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        <div>
          <label className="block text-xs font-medium text-slate-600">
            Specific Date
          </label>
          <input
            type="date"
            value={filters.date || ""}
            onChange={(e) => update("date", e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600">
            Start Date
          </label>
          <input
            type="date"
            value={filters.start_date || ""}
            onChange={(e) => update("start_date", e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600">
            End Date
          </label>
          <input
            type="date"
            value={filters.end_date || ""}
            onChange={(e) => update("end_date", e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm"
          />
        </div>

        <div className="grid grid-cols-2 gap-2">
          <div>
            <label className="block text-xs font-medium text-slate-600">
              Month
            </label>
            <select
              value={filters.month || ""}
              onChange={(e) => update("month", e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-sm"
            >
              <option value="">All</option>
              {MONTHS.map((m) => (
                <option key={m.value} value={m.value}>
                  {m.label}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600">
              Year
            </label>
            <select
              value={filters.year || ""}
              onChange={(e) => update("year", e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-sm"
            >
              <option value="">All</option>
              {availableYears.map((yr) => (
                <option key={yr} value={String(yr)}>
                  {yr}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600">
            Payment Way
          </label>
          <select
            value={filters.payment_way || ""}
            onChange={(e) => update("payment_way", e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-sm"
          >
            <option value="">All Payment Ways</option>
            {PAYMENT_WAYS.map((way) => (
              <option key={way} value={way}>
                {way}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600">
            For What
          </label>
          <select
            value={filters.category || ""}
            onChange={(e) => update("category", e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-sm"
          >
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat.id} value={String(cat.id)}>
                {cat.name}
              </option>
            ))}
          </select>
        </div>

        <div className="sm:col-span-2">
          <label className="block text-xs font-medium text-slate-600">
            Search Notes
          </label>
          <input
            type="text"
            value={filters.search || ""}
            onChange={(e) => update("search", e.target.value)}
            placeholder="Search in notes..."
            className="mt-1 w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm"
          />
        </div>
      </div>
    </div>
  );
}
