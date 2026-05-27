/**
 * Top navigation bar.
 * Author: Krisitan Jaksic (25253283) — individual submission
 * 
 * Adapts to auth state: hidden links when logged out, an Admin link only for
 * admins, and the current user's name plus a logout button when signed in.
 */
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/login");
  }

  return (
    <header className="navbar">
      <div className="navbar-brand">
        <span className="brand-mark">₪</span>
        <span className="brand-name">Kristotal</span>
      </div>

      {user && (
        <nav className="navbar-links">
          <NavLink to="/" end>
            Dashboard
          </NavLink>
          {user.role === "admin" && <NavLink to="/admin">Admin</NavLink>}
        </nav>
      )}

      {user && (
        <div className="navbar-user">
          <span className="user-pill">
            {user.username}
            {user.role === "admin" && <em className="role-tag">admin</em>}
          </span>
          <button className="btn btn-ghost" onClick={handleLogout}>
            Log out
          </button>
        </div>
      )}
    </header>
  );
}
