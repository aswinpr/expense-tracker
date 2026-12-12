import React, { createContext, useContext, useEffect, useState } from "react";
import { fetchMe, loginUser, registerUser, User } from "../api/auth";
import { getStoredTokens, setStoredTokens } from "../api/client";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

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

  const login = async (username: string, password: string) => {
    const data = await loginUser(username, password);
    setStoredTokens({ access: data.access, refresh: data.refresh });
    setUser(data.user);
  };

  const register = async (username: string, email: string, password: string) => {
    const data = await registerUser(username, email, password);
    setStoredTokens({ access: data.access, refresh: data.refresh });
    setUser(data.user);
  };

  const logout = () => {
    setStoredTokens(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return ctx;
}
