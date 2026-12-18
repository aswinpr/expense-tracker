import apiClient from "./client";
export const PAYMENT_WAYS = [
    "SBI Bank Account",
    "Kotak Bank Account",
    "Amazon Pay Wallet",
    "Amazon Gift Card",
    "In-Hand Cash",
    "ICICI Credit Card",
    "Amazon Pay Later",
    "Flipkart Pay Later",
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
export async function fetchAccounts() {
    const res = await apiClient.get("/accounts/");
    return res.data;
}
export async function createAccount(payload) {
    const res = await apiClient.post("/accounts/", payload);
    return res.data;
}
export async function updateAccount(id, payload) {
    const res = await apiClient.patch(`/accounts/${id}/`, payload);
    return res.data;
}
export async function repayAccount(id, payload) {
    const res = await apiClient.post(`/accounts/${id}/repay/`, payload);
    return res.data;
}
export async function fetchEmis() {
    const res = await apiClient.get("/emis/");
    return res.data;
}
export async function createEmi(payload) {
    const res = await apiClient.post("/emis/", payload);
    return res.data;
}
export async function convertTransactionToEmi(txId, payload) {
    const res = await apiClient.post(`/transactions/${txId}/convert-to-emi/`, payload);
    return res.data;
}
export async function payEmiInstallment(emiId, payload) {
    const res = await apiClient.post(`/emis/${emiId}/pay-installment/`, payload);
    return res.data;
}
export async function previewWorkbookImport(file) {
    const formData = new FormData();
    formData.append("file", file);
    const res = await apiClient.post("/import/workbook/preview/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
    });
    return res.data;
}
export async function commitWorkbookImport(payload) {
    const res = await apiClient.post("/import/workbook/commit/", payload);
    return res.data;
}
export async function bulkUpdateTransactions(payload) {
    const res = await apiClient.post("/transactions/bulk-update/", payload);
    return res.data;
}
export async function bulkDeleteTransactions(payload) {
    const res = await apiClient.post("/transactions/bulk-delete/", payload);
    return res.data;
}
export async function fetchMerchantRules() {
    const res = await apiClient.get("/merchant-rules/");
    return res.data;
}
export async function createMerchantRule(payload) {
    const res = await apiClient.post("/merchant-rules/", payload);
    return res.data;
}
export async function updateMerchantRule(id, payload) {
    const res = await apiClient.patch(`/merchant-rules/${id}/`, payload);
    return res.data;
}
export async function deleteMerchantRule(id) {
    await apiClient.delete(`/merchant-rules/${id}/`);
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

export async function reconcileCashAccount(accountId, payload) {
    const res = await apiClient.post(`/accounts/${accountId}/reconcile-cash/`, payload);
    return res.data;
}
