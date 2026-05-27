/**
 * Expense list / table.
 * Author: Krisitan Jaksic (25253283) — individual submission
 * 
 * Renders the (already filtered) expenses with edit and delete actions, plus a
 * friendly empty state. Amounts use a monospace font for tidy column alignment.
 */
function formatMoney(value) {
  return value.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export default function ExpenseList({ expenses, onEdit, onDelete }) {
  if (expenses.length === 0) {
    return (
      <div className="empty-state">
        <p>No expenses to show.</p>
        <span>Add one above, or adjust your search.</span>
      </div>
    );
  }

  return (
    <ul className="expense-list">
      {expenses.map((expense) => (
        <li key={expense.id} className="expense-row">
          <div className="expense-main">
            <span className="expense-category">{expense.category}</span>
            {expense.description && (
              <span className="expense-desc">{expense.description}</span>
            )}
          </div>
          <span className="expense-date">{expense.date}</span>
          <span className="expense-amount">${formatMoney(expense.amount)}</span>
          <div className="expense-actions">
            <button className="btn btn-small" onClick={() => onEdit(expense)}>
              Edit
            </button>
            <button
              className="btn btn-small btn-danger"
              onClick={() => onDelete(expense)}
            >
              Delete
            </button>
          </div>
        </li>
      ))}
    </ul>
  );
}
