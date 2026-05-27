# Kristotal — Personal Expense Tracker

A single-page web application for tracking personal spending. Users register and
log in, then add, search, edit, and delete their expenses, with a live running
total. Administrators get a separate dashboard to manage all user accounts and
audit activity across the system.

This project was built for Assignment 2 as an **individual submission**
by Kristian JAKSIC 25253283. It demonstrates a modern decoupled architecture
(React SPA + REST API + database) with authentication, role-based access
control, and full CRUD operations across three conceptual entities. See
`CONTRIBUTORS.md` for the full authorship statement.

---

## What problem does it solve?

Keeping track of where money goes is tedious in a spreadsheet and overkill in a
full budgeting suite. Kristotal is a focused, fast tracker: log an expense in a
couple of seconds, search your history as you type, and see your total update
instantly — all without a page reload.

## Core features

- **Authentication** — register / log in with password hashing (bcrypt) and
  stateless **JWT** sessions.
- **Role-based access control** — regular users manage only their own data;
  admins get an additional management area.
- **Full CRUD** on expenses (create, read, update, delete), scoped per user.
- **Live search** — the expense list filters in real time as you type, with no
  page reload.
- **Admin dashboard** — view/manage all accounts (promote, demote, delete) and
  review an activity log of logins, logouts, and CRUD operations.
- **Single-page application** — one `index.html`; React rewrites the view
  client-side via React Router.

## Entities (3)

| Entity          | Collection      | CRUD surface                            |
| --------------- | --------------- | --------------------------------------- |
| `user`          | `users`         | register, login, admin role change/delete |
| `expense_item`  | `expenses`      | create, read (+search), update, delete  |
| `user_activity` | `user_activity` | created on actions; read by admin       |

---

## Tech stack

| Layer     | Technology                                    |
| --------- | --------------------------------------------- |
| Frontend  | React 18 + Vite, React Router, axios          |
| Backend   | FastAPI (Python), Motor (async MongoDB driver)|
| Database  | MongoDB                                        |
| Auth      | JWT (python-jose) + bcrypt (passlib)           |

---

## Getting started

You need **Python 3.10+**, **Node.js 18+**, and a running **MongoDB** (local, or
a free MongoDB Atlas cluster).

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # then edit .env (set MONGO_URI and JWT_SECRET)
python seed.py                     # optional: load sample data + demo accounts
uvicorn app.main:app --reload      # API at http://localhost:8000
```

Interactive API docs: <http://localhost:8000/docs>

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env               # optional: only if your API isn't on :8000
npm run dev                        # app at http://localhost:5173
```

### Demo accounts (after running `seed.py`)

| Role  | Username | Password   |
| ----- | -------- | ---------- |
| Admin | `admin`  | `admin123` |
| User  | `demo`   | `demo123`  |

> These seed credentials are for local development only — change them before any
> real deployment.

---

## Folder structure

```
expense-tracker/
├── README.md                 # this file
├── CONTRIBUTORS.md           # author & workload statement (individual)
├── .gitignore
│
├── backend/                  # FastAPI + MongoDB API
│   ├── requirements.txt      # Python dependencies
│   ├── .env.example          # environment template (copy to .env)
│   ├── seed.py               # populates sample data + demo accounts
│   ├── database_export/      # JSON exports of each collection (submission)
│   └── app/
│       ├── main.py           # app entry point, CORS, router registration
│       ├── config.py         # settings loaded from environment
│       ├── database.py       # MongoDB client + collections
│       ├── security.py       # password hashing + JWT helpers
│       ├── dependencies.py   # auth dependencies (current user, admin guard)
│       ├── models.py         # Pydantic request/response schemas
│       ├── services.py       # activity-logging helper
│       └── routers/          # endpoints grouped by feature
│           ├── auth.py       #   register / login / logout / me
│           ├── expenses.py   #   expense CRUD + search
│           ├── users.py      #   admin: manage accounts
│           └── activity.py   #   admin: activity log
│
└── frontend/                 # React single-page app
    ├── index.html            # the single HTML file
    ├── package.json          # Node dependencies + scripts
    ├── vite.config.js
    ├── .env.example
    └── src/
        ├── main.jsx          # mounts app inside router + auth provider
        ├── App.jsx           # routes (and route guards)
        ├── styles.css        # design system
        ├── api/client.js     # axios instance (token injection, 401 handling)
        ├── context/AuthContext.jsx
        ├── components/        # Navbar, SearchBar, ExpenseForm, ExpenseList, ProtectedRoute
        └── pages/             # Login, Register, Dashboard, Admin
```

---

## API overview

| Method | Endpoint                | Access | Purpose                       |
| ------ | ----------------------- | ------ | ----------------------------- |
| POST   | `/auth/register`        | public | Create an account             |
| POST   | `/auth/login`           | public | Get a JWT                     |
| POST   | `/auth/logout`          | user   | Record logout                 |
| GET    | `/auth/me`              | user   | Current user profile          |
| GET    | `/expenses?q=`          | user   | List/search own expenses      |
| POST   | `/expenses`             | user   | Create an expense             |
| PUT    | `/expenses/{id}`        | user   | Update an expense             |
| DELETE | `/expenses/{id}`        | user   | Delete an expense             |
| GET    | `/users`                | admin  | List all accounts             |
| PATCH  | `/users/{id}/role`      | admin  | Change a user's role          |
| DELETE | `/users/{id}`           | admin  | Delete a user + their data    |
| GET    | `/activity`             | admin  | View the activity log         |