/**
 * Dashboard — the main authenticated screen.
 * Author: Krisitan Jaksic (25253283) — individual submission
 *
 * Responsibilities:
 *  - Load the current user's expenses once on mount.
 *  - Provide live (client-side) search for instant filtering as the user types.
 *  - Show a running total of the filtered set.
 *  - Create, edit, and delete expenses (the full CRUD cycle), updating local
 *    state optimistically-ish so the UI stays responsive.
 */
import { useEffect, useMemo, useState } from "react";
import api from "../api/client.js";
import ExpenseForm from "../components/ExpenseForm.jsx";
import ExpenseList from "../components/ExpenseList.jsx";
import SearchBar from "../components/SearchBar.jsx";
import { useAuth } from "../context/AuthContext.jsx";

export default function Dashboard() {
  const { user } = useAuth();

  const [expenses, setExpenses] = useState([]);
  const [search, setSearch] = useState("");
  const [editing, setEditing] = useState(null); // expense being edited, or null
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Fetch expenses once when the page loads.
  useEffect(() => {
    let active = true; // guard against setting state after unmount
    api
      .get("/expenses")
      .then((res) => {
        if (active) setExpenses(res.data);
      })
      .catch(() => active && setError("Could not load expenses."))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, []);

  // Live search: filter in memory so results update instantly per keystroke.
  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase();
    if (!term) return expenses;
    return expenses.filter(
      (e) =>
        e.category.toLowerCase().includes(term) ||
        (e.description || "").toLowerCase().includes(term)
    );
  }, [expenses, search]);

  // Total of whatever is currently visible.
  const total = useMemo(
    () => filtered.reduce((sum, e) => sum + e.amount, 0),
    [filtered]
  );

  async function handleCreate(data) {
    try {
      const res = await api.post("/expenses", data);
      setExpenses((prev) => [res.data, ...prev]);
    } catch {
      setError("Could not add the expense.");
    }
  }

  async function handleUpdate(data) {
    try {
      const res = await api.put(`/expenses/${editing.id}`, data);
      setExpenses((prev) =>
        prev.map((e) => (e.id === editing.id ? res.data : e))
      );
      setEditing(null);
    } catch {
      setError("Could not save changes.");
    }
  }

  async function handleDelete(expense) {
    // Simple confirmation prevents accidental data loss.
    if (!window.confirm(`Delete "${expense.category}" expense?`)) return;
    try {
      await api.delete(`/expenses/${expense.id}`);
      setExpenses((prev) => prev.filter((e) => e.id !== expense.id));
    } catch {
      setError("Could not delete the expense.");
    }
  }

  return (
    <div className="dashboard">
      <header className="dashboard-head">
        <div>
          <p className="page-eyebrow">Hello, {user.username}</p>
          <h1 className="page-title">Your expenses</h1>
        </div>
        <div className="total-card">
          <span className="total-label">
            {search ? "Filtered total" : "Total spent"}
          </span>
          <span className="total-value">
            $
            {total.toLocaleString(undefined, {
              minimumFractionDigits: 2,
              maximumFractionDigits: 2,
            })}
          </span>
        </div>
      </header>

      {/* One form drives both adding and editing. */}
      <ExpenseForm
        initial={editing}
        onSubmit={editing ? handleUpdate : handleCreate}
        onCancel={() => setEditing(null)}
      />

      <SearchBar value={search} onChange={setSearch} />

      {error && <p className="form-error">{error}</p>}

      {loading ? (
        <p className="muted">Loading expenses…</p>
      ) : (
        <ExpenseList
          expenses={filtered}
          onEdit={setEditing}
          onDelete={handleDelete}
        />
      )}
    </div>
  );
}
