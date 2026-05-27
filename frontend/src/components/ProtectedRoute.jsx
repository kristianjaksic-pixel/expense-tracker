/**
 * Route guard.
 * Author: Krisitan Jaksic (25253283) — individual submission
 * 
 * Redirects unauthenticated users to /login. When `adminOnly` is set, non-admin
 * users are bounced back to the dashboard.
 */
import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function ProtectedRoute({ children, adminOnly = false }) {
  const { user } = useAuth();

  if (!user) {
    return <Navigate to="/login" replace />;
  }
  if (adminOnly && user.role !== "admin") {
    return <Navigate to="/" replace />;
  }
  return children;
}
