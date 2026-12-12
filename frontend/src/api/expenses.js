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
];
function buildQueryParams(filters) {
    const params = {};
    Object.keys(filters).forEach((key) => {
        const val = filters[key];
        if (val !== undefined && val !== "") {
            params[key] = val;
        }
    });
    return params;
}
export async function fetchCategories() {
    const res = await apiClient.get("/categories/");
    return res.data;
}
export async function createCategory(name) {
    const res = await apiClient.post("/categories/", { name });
    return res.data;
}
export async function deleteCategory(id) {
    await apiClient.delete(`/categories/${id}/`);
}
export async function fetchPaymentWays() {
    const res = await apiClient.get("/payment-ways/");
    return res.data;
}
export async function createPaymentWay(name, defaultEntryType = "expense") {
    const res = await apiClient.post("/payment-ways/", {
        name,
        default_entry_type: defaultEntryType,
    });
    return res.data;
}
export async function fetchTransactions(filters = {}) {
    const res = await apiClient.get("/transactions/", {
        params: buildQueryParams(filters),
    });
    return res.data;
}
export async function createTransaction(payload) {
    const res = await apiClient.post("/transactions/", payload);
    return res.data;
}
export async function updateTransaction(id, payload) {
    const res = await apiClient.patch(`/transactions/${id}/`, payload);
    return res.data;
}
export async function deleteTransaction(id) {
    await apiClient.delete(`/transactions/${id}/`);
}
export async function fetchSummary(filters = {}) {
    const res = await apiClient.get("/transactions/summary/", {
        params: buildQueryParams(filters),
    });
    return res.data;
}
export async function fetchAnalytics(filters = {}) {
    const res = await apiClient.get("/transactions/analytics/", {
        params: buildQueryParams(filters),
    });
    return res.data;
}
export async function downloadTransactionsCsv(filters = {}, filename = "expenses_export.csv") {
    const res = await apiClient.get("/transactions/export/", {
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
