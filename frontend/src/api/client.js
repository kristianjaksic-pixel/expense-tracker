/**
 * Central API client.
 * Author: Krisitan Jaksic (25253283) — individual submission
 * 
 * A single configured axios instance is reused across the app. A request
 * interceptor attaches the JWT (if present) to every call, and a response
 * interceptor clears an expired/invalid token so the UI can redirect to login.
 */
import axios from "axios";

const baseURL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({ baseURL });

// Key under which we persist the JWT in localStorage.
export const TOKEN_KEY = "expense_tracker_token";

// Attach the bearer token to outgoing requests.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// If the server rejects our token, drop it. AuthContext reacts to this on its
// next check and sends the user back to the login screen.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem(TOKEN_KEY);
    }
    return Promise.reject(error);
  }
);

export default api;
