# Author & Workload Statement

This assignment was completed **individually**. All files in this repository were
written and are authored solely by:

| Name           | Student ID   | Submission type |
| -------------  | ------------ | --------------- |
| Kristian Jaksic| 25253283     | Individual      |

As an individual submission, the group component is assessed as part of the
individual work (per the assignment brief). There are no other contributors.

## Files authored (all by the sole author)

**Backend** (`backend/`)
- `app/main.py` — application entry point, CORS, router registration
- `app/config.py` — environment-based settings
- `app/database.py` — MongoDB connection and collections
- `app/security.py` — password hashing and JWT helpers
- `app/dependencies.py` — auth dependencies (current user, admin guard)
- `app/models.py` — Pydantic request/response schemas
- `app/services.py` — activity-logging helper
- `app/routers/auth.py`, `app/routers/expenses.py`, `app/routers/users.py`, `app/routers/activity.py`
- `seed.py`, `requirements.txt`, `.env.example`, `database_export/*`

**Frontend** (`frontend/`)
- `index.html`, `package.json`, `vite.config.js`, `.env.example`
- `src/main.jsx`, `src/App.jsx`, `src/styles.css`
- `src/api/client.js`, `src/context/AuthContext.jsx`
- `src/components/*` — Navbar, ProtectedRoute, SearchBar, ExpenseForm, ExpenseList
- `src/pages/*` — Login, Register, Dashboard, Admin

**Project**
- `README.md`, `CONTRIBUTORS.md`, `.gitignore`

## Evidence of individual contribution
- Each source file carries a header comment declaring the author.
- The Git commit history (single contributor) records the work over time.