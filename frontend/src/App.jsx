/**
 * Top-level routing for the single-page application.
 * Author: Krisitan Jaksic (25253283) — individual submission
 *
 * All navigation happens client-side (no full page reloads), satisfying the
 * SPA requirement. Routes are guarded by <ProtectedRoute>, which also enforces
 * the admin-only area.
 */
import { Navigate, Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import { useAuth } from "./context/AuthContext.jsx";
import Admin from "./pages/Admin.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";

export default function App() {
  const { loading } = useAuth();

  // Avoid rendering routes until we know whether a stored session is valid.
  if (loading) {
    return <div className="app-loading">Loading…</div>;
  }

  return (
    <>
      <Navbar />
      <main className="app-main">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          {/* Any signed-in user */}
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />

          {/* Admins only */}
          <Route
            path="/admin"
            element={
              <ProtectedRoute adminOnly>
                <Admin />
              </ProtectedRoute>
            }
          />

          {/* Unknown paths fall back to the dashboard. */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </>
  );
}
