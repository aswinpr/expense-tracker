import apiClient from "./client";
export async function registerUser(username, email, password) {
    const res = await apiClient.post("/auth/register/", {
        username,
        email,
        password,
    });
    return res.data;
}
export async function loginUser(username, password) {
    const res = await apiClient.post("/auth/login/", {
        username,
        password,
    });
    return res.data;
}
export async function fetchMe() {
    const res = await apiClient.get("/auth/me/");
    return res.data;
}
