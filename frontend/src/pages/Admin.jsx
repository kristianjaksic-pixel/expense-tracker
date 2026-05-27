/**
 * Admin page.
 * Author: Krisitan Jaksic (25253283) — individual submission
 * 
 * Two tabs satisfy the brief's admin requirements:
 *  - Users: list all accounts, promote/demote roles, delete accounts.
 *  - Activity: view the audit log of logins, logouts, and CRUD operations.
 */
import { useEffect, useState } from "react";
import api from "../api/client.js";
import { useAuth } from "../context/AuthContext.jsx";

export default function Admin() {
  const { user } = useAuth();
  const [tab, setTab] = useState("users");

  const [users, setUsers] = useState([]);
  const [activity, setActivity] = useState([]);
  const [error, setError] = useState("");

  // Load users when the Users tab is active; activity for the Activity tab.
  useEffect(() => {
    setError("");
    if (tab === "users") {
      api
        .get("/users")
        .then((res) => setUsers(res.data))
        .catch(() => setError("Could not load users."));
    } else {
      api
        .get("/activity")
        .then((res) => setActivity(res.data))
        .catch(() => setError("Could not load activity."));
    }
  }, [tab]);

  async function toggleRole(target) {
    const nextRole = target.role === "admin" ? "user" : "admin";
    try {
      const res = await api.patch(`/users/${target.id}/role`, { role: nextRole });
      setUsers((prev) => prev.map((u) => (u.id === target.id ? res.data : u)));
    } catch {
      setError("Could not update role.");
    }
  }

  async function deleteUser(target) {
    if (!window.confirm(`Delete account "${target.username}" and its expenses?`))
      return;
    try {
      await api.delete(`/users/${target.id}`);
      setUsers((prev) => prev.filter((u) => u.id !== target.id));
    } catch (err) {
      setError(err.response?.data?.detail || "Could not delete user.");
    }
  }

  return (
    <div className="admin">
      <header className="dashboard-head">
        <div>
          <p className="page-eyebrow">Administration</p>
          <h1 className="page-title">Manage Ledger</h1>
        </div>
      </header>

      <div className="tabs">
        <button
          className={tab === "users" ? "tab active" : "tab"}
          onClick={() => setTab("users")}
        >
          User accounts
        </button>
        <button
          className={tab === "activity" ? "tab active" : "tab"}
          onClick={() => setTab("activity")}
        >
          Activity log
        </button>
      </div>

      {error && <p className="form-error">{error}</p>}

      {tab === "users" ? (
        <table className="data-table">
          <thead>
            <tr>
              <th>Username</th>
              <th>Email</th>
              <th>Role</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id}>
                <td>{u.username}</td>
                <td>{u.email}</td>
                <td>
                  <span className={`role-badge role-${u.role}`}>{u.role}</span>
                </td>
                <td className="row-actions">
                  <button className="btn btn-small" onClick={() => toggleRole(u)}>
                    {u.role === "admin" ? "Demote" : "Promote"}
                  </button>
                  {/* Never offer to delete your own account. */}
                  {u.id !== user.id && (
                    <button
                      className="btn btn-small btn-danger"
                      onClick={() => deleteUser(u)}
                    >
                      Delete
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>When</th>
              <th>User</th>
              <th>Action</th>
              <th>Detail</th>
            </tr>
          </thead>
          <tbody>
            {activity.map((a) => (
              <tr key={a.id}>
                <td>{new Date(a.timestamp).toLocaleString()}</td>
                <td>{a.username}</td>
                <td>
                  <span className="action-tag">{a.action}</span>
                </td>
                <td>{a.detail}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
