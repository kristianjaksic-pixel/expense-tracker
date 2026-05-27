/**
 * Authentication context.
 * Author: Krisitan Jaksic (25253283) — individual submission
 * 
 * Holds the current user and exposes login / register / logout. The JWT is
 * persisted in localStorage so a page refresh keeps the user signed in; on load
 * we validate it by fetching the user's profile from /auth/me.
 */
import { createContext, useContext, useEffect, useState } from "react";
import api, { TOKEN_KEY } from "../api/client.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  // `loading` is true until we have checked any stored token, so protected
  // routes don't flash the login screen on a hard refresh.
  const [loading, setLoading] = useState(true);

  // On first mount, restore the session from a stored token (if any).
  useEffect(() => {
    const token = localStorage.getItem(TOKEN_KEY);
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .get("/auth/me")
      .then((res) => setUser(res.data))
      .catch(() => localStorage.removeItem(TOKEN_KEY))
      .finally(() => setLoading(false));
  }, []);

  // Log in with username + password. The backend expects form-encoded data
  // because it uses the OAuth2 password flow.
  async function login(username, password) {
    const form = new URLSearchParams();
    form.append("username", username);
    form.append("password", password);
    const res = await api.post("/auth/login", form);
    localStorage.setItem(TOKEN_KEY, res.data.access_token);
    setUser(res.data.user);
    return res.data.user;
  }

  // Register a new account, then log in automatically for a smooth flow.
  async function register(username, email, password) {
    await api.post("/auth/register", { username, email, password });
    return login(username, password);
  }

  async function logout() {
    try {
      await api.post("/auth/logout"); // best-effort audit log
    } finally {
      localStorage.removeItem(TOKEN_KEY);
      setUser(null);
    }
  }

  const value = { user, loading, login, register, logout };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// Convenience hook so components can read auth state with one import.
export function useAuth() {
  return useContext(AuthContext);
}
