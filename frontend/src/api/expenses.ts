import apiClient from "./client";

export const PAYMENT_WAYS = [
  "GPay UPI",
  "GPay Rewards",
  "Amazon Pay UPI",
  "Amazon Pay Later",
  "Amazon Pay Wallet",
  "Amazon Pay Gift Card",
  "Debit Card",
  "ATM",
  "ICICI Credit Card",
  "Send by Brother",
  "Salary",
] as const;

export type PaymentWay = (typeof PAYMENT_WAYS)[number];

export interface Category {
  id: number;
  name: string;
  is_default: boolean;
}

export interface Transaction {
  id: number;
  amount: string;
  transaction_date: string;
  category: number;
  category_name: string;
  payment_way: PaymentWay;
  entry_type: "expense" | "income";
  notes: string;
  created_at: string;
  updated_at: string;
}

export interface TransactionPayload {
  amount: string;
  transaction_date: string;
  category: number;
  payment_way: PaymentWay;
  notes?: string;
}

export interface TransactionFilters {
  date?: string;
  start_date?: string;
  end_date?: string;
  month?: string;
  year?: string;
  payment_way?: string;
  category?: string;
  search?: string;
}

export interface PaginatedTransactions {
  count: number;
  next: string | null;
  previous: string | null;
  results: Transaction[];
}

export interface PeriodSummary {
  date?: string;
  year?: number;
  month?: number;
  inflows: string;
  outflows: string;
  net: string;
  credit_usage: string;
  count: number;
}

export interface SummaryResponse {
  total_inflows: string;
  total_outflows: string;
  net_balance: string;
  credit_usage: string;
  daily_totals: PeriodSummary[];
  monthly_totals: PeriodSummary[];
  yearly_totals: PeriodSummary[];
}

export interface KpiSummary {
  total_inflows: string;
  total_outflows: string;
  net_savings: string;
  credit_usage: string;
  average_daily_spend: string;
  highest_spending_day: { date: string; amount: string } | null;
  top_category: { id: number; name: string; amount: string } | null;
  most_used_payment_way: {
    payment_way: PaymentWay;
    count: number;
    amount: string;
  } | null;
}

export interface DailySeriesPoint {
  date: string;
  outflows: string;
  inflows: string;
}

export interface MonthlySeriesPoint {
  year: number;
  month: number;
  label: string;
  expenses: string;
  inflows: string;
  net: string;
}

export interface CategoryBreakdownItem {
  category_id: number;
  category_name: string;
  amount: string;
  percentage: string;
  count: number;
}

export interface PaymentWayBreakdownItem {
  payment_way: PaymentWay;
  amount: string;
  count: number;
  is_credit: boolean;
  is_inflow: boolean;
}

export interface AnalyticsResponse {
  kpi_summary: KpiSummary;
  daily_series: DailySeriesPoint[];
  monthly_series: MonthlySeriesPoint[];
  category_breakdown: CategoryBreakdownItem[];
  payment_way_breakdown: PaymentWayBreakdownItem[];
}

function buildQueryParams(filters: TransactionFilters): Record<string, string> {
  const params: Record<string, string> = {};
  (Object.keys(filters) as (keyof TransactionFilters)[]).forEach((key) => {
    const val = filters[key];
    if (val !== undefined && val !== "") {
      params[key] = val;
    }
  });
  return params;
}

export async function fetchCategories(): Promise<Category[]> {
  const res = await apiClient.get<Category[]>("/categories/");
  return res.data;
}

export async function createCategory(name: string): Promise<Category> {
  const res = await apiClient.post<Category>("/categories/", { name });
  return res.data;
}

export async function deleteCategory(id: number): Promise<void> {
  await apiClient.delete(`/categories/${id}/`);
}

export async function fetchTransactions(
  filters: TransactionFilters = {}
): Promise<PaginatedTransactions> {
  const res = await apiClient.get<PaginatedTransactions>("/transactions/", {
    params: buildQueryParams(filters),
  });
  return res.data;
}

export async function createTransaction(
  payload: TransactionPayload
): Promise<Transaction> {
  const res = await apiClient.post<Transaction>("/transactions/", payload);
  return res.data;
}

export async function updateTransaction(
  id: number,
  payload: Partial<TransactionPayload>
): Promise<Transaction> {
  const res = await apiClient.patch<Transaction>(`/transactions/${id}/`, payload);
  return res.data;
}

export async function deleteTransaction(id: number): Promise<void> {
  await apiClient.delete(`/transactions/${id}/`);
}

export async function fetchSummary(
  filters: TransactionFilters = {}
): Promise<SummaryResponse> {
  const res = await apiClient.get<SummaryResponse>("/transactions/summary/", {
    params: buildQueryParams(filters),
  });
  return res.data;
}

export async function fetchAnalytics(
  filters: TransactionFilters = {}
): Promise<AnalyticsResponse> {
  const res = await apiClient.get<AnalyticsResponse>(
    "/transactions/analytics/",
    {
      params: buildQueryParams(filters),
    }
  );
  return res.data;
}

export async function downloadTransactionsCsv(
  filters: TransactionFilters = {},
  filename = "expenses_export.csv"
): Promise<void> {
  const res = await apiClient.get<Blob>("/transactions/export/", {
    params: buildQueryParams(filters),
    responseType: "blob",
  });
  const url = window.URL.createObjectURL(res.data);
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", filename);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}
