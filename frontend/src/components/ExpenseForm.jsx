/**
 * Expense form, reused for both creating and editing.
 * Author: Krisitan Jaksic (25253283) — individual submission
 * 
 * When `initial` is provided the form is in edit mode (pre-filled); otherwise
 * it creates a new expense. Keeping one form for both avoids duplicated markup.
 */
import { useEffect, useState } from "react";

const EMPTY = {
  amount: "",
  category: "",
  description: "",
  date: new Date().toISOString().slice(0, 10), // default to today (YYYY-MM-DD)
};

// A small, sensible category list keeps data consistent and search meaningful.
const CATEGORIES = [
  "Groceries",
  "Transport",
  "Dining",
  "Utilities",
  "Health",
  "Entertainment",
  "Shopping",
  "Other",
];

export default function ExpenseForm({ initial, onSubmit, onCancel }) {
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState("");
  const isEditing = Boolean(initial);

  // Load an expense into the form when entering edit mode.
  useEffect(() => {
    if (initial) {
      setForm({
        amount: String(initial.amount),
        category: initial.category,
        description: initial.description || "",
        date: initial.date,
      });
    } else {
      setForm(EMPTY);
    }
  }, [initial]);

  function update(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  function handleSubmit(e) {
    e.preventDefault();
    setError("");

    const amount = parseFloat(form.amount);
    if (isNaN(amount) || amount <= 0) {
      setError("Amount must be a positive number.");
      return;
    }
    if (!form.category) {
      setError("Please choose a category.");
      return;
    }

    onSubmit({
      amount,
      category: form.category,
      description: form.description.trim(),
      date: form.date,
    });

    if (!isEditing) setForm(EMPTY); // reset after adding a new one
  }

  return (
    <form className="expense-form" onSubmit={handleSubmit}>
      <h3>{isEditing ? "Edit expense" : "Add an expense"}</h3>

      <div className="form-row">
        <label>
          Amount
          <input
            type="number"
            step="0.01"
            min="0"
            value={form.amount}
            onChange={(e) => update("amount", e.target.value)}
            placeholder="0.00"
            required
          />
        </label>
        <label>
          Category
          <select
            value={form.category}
            onChange={(e) => update("category", e.target.value)}
            required
          >
            <option value="">Select…</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </label>
        <label>
          Date
          <input
            type="date"
            value={form.date}
            onChange={(e) => update("date", e.target.value)}
            required
          />
        </label>
      </div>

      <label>
        Description
        <input
          type="text"
          value={form.description}
          onChange={(e) => update("description", e.target.value)}
          placeholder="Optional note"
          maxLength={200}
        />
      </label>

      {error && <p className="form-error">{error}</p>}

      <div className="form-actions">
        <button type="submit" className="btn btn-primary">
          {isEditing ? "Save changes" : "Add expense"}
        </button>
        {isEditing && (
          <button type="button" className="btn btn-ghost" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
