import React, { createContext, useContext, useEffect, useState } from "react";
import { fetchMe, loginUser, registerUser } from "../api/auth";
import { getStoredTokens, setStoredTokens } from "../api/client";
const AuthContext = createContext(undefined);
export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);
    useEffect(() => {
        const tokens = getStoredTokens();
        if (!tokens?.access) {
            setLoading(false);
            return;
        }
        fetchMe()
            .then((me) => setUser(me))
            .catch(() => {
            setStoredTokens(null);
            setUser(null);
        })
            .finally(() => setLoading(false));
    }, []);
    const login = async (username, password) => {
        const data = await loginUser(username, password);
        setStoredTokens({ access: data.access, refresh: data.refresh });
        setUser(data.user);
    };
    const register = async (username, email, password) => {
        const data = await registerUser(username, email, password);
        setStoredTokens({ access: data.access, refresh: data.refresh });
        setUser(data.user);
    };
    const logout = () => {
        setStoredTokens(null);
        setUser(null);
    };
    return (<AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>);
}
export function useAuth() {
    const ctx = useContext(AuthContext);
    if (!ctx) {
        throw new Error("useAuth must be used within AuthProvider");
    }
    return ctx;
}
