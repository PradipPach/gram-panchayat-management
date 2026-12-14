# Gram Panchayat Management System

A web application to manage the work of a Gram Panchayat: citizens, property, tax collection and receipts,
water bills, certificates, complaints, schemes, development projects, accounts, Gram Sabha and reports.
It has a login page and **role-based access**: every user (Sarpanch, Gram Sevak, Computer Operator, Citizen, ...)
sees and does only the work of their own role. The screens show English with Marathi sub-labels.

| | |
|---|---|
| **Author** | Kiran Nitin Dhangar |
| **Course** | MCA - Mini Project |
| **GitHub username** | `YOUR_GITHUB_USERNAME`  (replace this with your own, see Step 9) |
| **GitHub repository** | `https://github.com/YOUR_GITHUB_USERNAME/gram-panchayat-management-system` |

---

## 1. Technology used
| Part | Technology |
|---|---|
| Frontend (screens) | HTML, CSS, JavaScript (`fetch` API calls) |
| Backend / REST API | Python 3 with FastAPI |
| Database | MySQL 8 (SQLAlchemy is used to talk to it) |
| Login security | JWT token + bcrypt password hashing + API rate limits |
| PDF receipt | ReportLab |
| Testing | pytest |

Flow: **Screen --(fetch + JWT)--> FastAPI REST API --(SQLAlchemy)--> MySQL**

## 2. Requirements

### Software
| Software | Version | Download |
|---|---|---|
| Python | 3.10 or newer (tested on 3.12) | https://www.python.org/downloads/ (tick "Add Python to PATH") |
| MySQL Server + MySQL Workbench | 8.0 or newer | https://dev.mysql.com/downloads/installer/ |
| Web browser | Chrome / Edge / Firefox (latest) | - |
| Git | any recent version | https://git-scm.com/downloads |
| Code editor (optional) | VS Code | https://code.visualstudio.com/ |

### Hardware
Any computer with 4 GB RAM, 1 GB free disk space and Windows 10/11, Linux or macOS.

### Python packages (installed automatically by `pip install -r requirements.txt`)
fastapi, uvicorn, sqlalchemy (2.x), pymysql, cryptography, pyjwt, bcrypt, reportlab, httpx, pytest

## 3. Features
- Home page and login page (username dropdown + password), logout
- 20 modules: Dashboard, Citizens, Families, Birth and Death, Certificates, Property, Tax, Water Bill, Employees,
  Attendance, Complaints, Government Schemes, Development Projects, Income and Expense, Gram Sabha, Online Payment,
  Notifications, Documents, Reports, Role-Based Access
- Role-based menu: each role gets only its own modules; some roles are view-only on some modules
- A Citizen sees only own records
- Tax demand generation (area x rate), pending amount, penalty after due date
- Payment entry reduces the pending tax; PDF receipt download
- Dashboard numbers, complaints chart, defaulters report, income vs expense report
- Search, add record forms and status tags on every module screen

## 4. Folder structure
```
gram-panchayat/
├── README.md
├── .gitignore
├── frontend/
│   └── index.html             all screens
└── backend/
    ├── requirements.txt
    ├── schema.sql             MySQL CREATE TABLE script
    ├── export_schema.py       creates schema.sql from the table definitions
    ├── .env.example
    ├── pytest.ini
    ├── tests/test_api.py      6 automatic tests
    └── app/
        ├── main.py            starts the app, creates tables, adds sample data, serves the screens
        ├── config.py          database url, secret key, tax rate, penalty
        ├── database.py        MySQL connection
        ├── tables.py          all 19 tables
        ├── security.py        bcrypt + JWT
        ├── access.py          role -> modules and view-only rules
        ├── deps.py            login check and role check for every endpoint
        ├── seed.py            sample data and 8 demo users
        └── routers/           auth.py, modules.py (modules 2-19), extra.py (tax, receipt, reports)
```

## 5. Step-by-step: run the project on your computer (Windows)

**Step 1 - Install the software.** Install Python (tick "Add Python to PATH"), MySQL Server with Workbench, and Git.
Remember the MySQL **root password** you set during installation.

**Step 2 - Get the project.** Unzip the project folder (or clone it, see Step 9) and open the `gram-panchayat` folder.
Open a terminal (PowerShell or Command Prompt) inside it.

**Step 3 - Create the database.** Open MySQL Workbench, connect, and run:
```sql
CREATE DATABASE gram_panchayat CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```
(Optional: run `backend/schema.sql` instead. The app also creates all tables by itself on the first start.)

**Step 4 - Go to the backend folder.**
```
cd backend
```

**Step 5 - Create a virtual environment (recommended) and install packages.**
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
(Linux/Mac: `source venv/bin/activate`)

**Step 6 - Set the database password and secret key.** Use your own MySQL root password.
If the password has special characters like `@` or `#`, replace them with `%40` or `%23` in the URL.
```
set DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/gram_panchayat?charset=utf8mb4
set SECRET_KEY=type-a-long-random-text-here-at-least-32-characters
```
(PowerShell: `$env:DATABASE_URL="..."` and `$env:SECRET_KEY="..."`. Linux/Mac: `export DATABASE_URL=...`)

**Step 7 - Start the server.**
```
uvicorn app.main:app --reload
```
On the first start the tables are created and sample data is added. Keep this window open.

**Step 8 - Open the application.**
- Screens: **http://localhost:8000**
- API documentation (test every endpoint): **http://localhost:8000/docs**

Enter a demo username and password in the login form on the front page, then click **Login**.

## 6. Demo users (username / password)
| Role | Username | Password |
|---|---|---|
| Sarpanch | sarpanch | sarpanch@123 |
| Upsarpanch | upsarpanch | upsarpanch@123 |
| Gram Sevak (all modules) | gramsevak | gramsevak@123 |
| Member | member | member@123 |
| Computer Operator | operator | operator@123 |
| Water Staff | water | water@123 |
| Sanitation Staff | sanitation | sanitation@123 |
| Citizen | citizen | citizen@123 |

Before real use, remove the demo credentials from `frontend/index.html` and change all passwords and the `SECRET_KEY`.

## 7. Run the tests
Tests use a temporary SQLite file, so MySQL is not needed:
```
cd backend
python -m pytest
```
Expected result: `6 passed`.

## 8. How it works
1. `POST /api/auth/login` checks the bcrypt password and returns a JWT token that carries the role.
2. The screen sends `Authorization: Bearer <token>` with every request.
3. `deps.allow()` checks the role on every endpoint. No access = 403. A view-only module = 403 on add, edit, delete.
4. A Citizen gets only records with their own name or created by them.
5. API requests are limited per client IP: login is capped at 10 requests/minute, other auth calls at 60/minute, and reads/writes at 120/60 requests per minute respectively. Exceeding a limit returns HTTP 429 with `Retry-After`.

The limiter is in-memory and per server process. For multi-worker or multi-instance production deployments, use a shared store such as Redis and configure trusted proxy addresses; this app deliberately ignores untrusted forwarding headers.

### API list
| Area | Endpoint |
|---|---|
| Login | `POST /api/auth/login`, `GET /api/auth/me` |
| Modules 2-19 | `GET /api/modules/{id}`, `POST /api/modules/{id}`, `PUT /api/modules/{id}/{rid}/status`, `DELETE /api/modules/{id}/{rid}` |
| Dashboard | `GET /api/dashboard` |
| Tax | `POST /api/tax/generate-demands?year=2026-27`, `GET /api/tax/{property_code}/due` |
| Receipt | `GET /api/payments/{TX code}/receipt` (PDF) |
| Reports | `GET /api/reports/defaulters`, `GET /api/reports/income-expense` |
| Roles | `GET /api/roles/matrix` |

Module numbers: 2 Citizens, 3 Families, 4 Birth/Death, 5 Certificates, 6 Property, 7 Tax, 8 Water Bill, 9 Employees,
10 Attendance, 11 Complaints, 12 Schemes, 13 Projects, 14 Income/Expense, 15 Gram Sabha, 16 Payments,
17 Notifications, 18 Documents, 19 Reports. (1 = Dashboard, 20 = Role-Based Access screen.)

### Database tables
users, citizens, families, birth_death, certificates, properties, tax_demands, water_bills, employees, attendance,
complaints, scheme_applications, development_projects, income_expense, gram_sabha, payments, notifications,
documents, reports. Each module table has: id, code, its fields, status, created_by, created_at.

### Tax logic
- Amount = area (sq ft) x 2.2 (house 1.50 + water 0.50 + lighting 0.20). Change it in `config.py`.
- Penalty = 2% of the pending amount for every month after 31 December.
- In the Online Payment module, type the property code (for example `P202`) in "Paid for": the pending tax of that
  property is reduced and its status becomes Partial or Paid.

## 9. Upload the project to GitHub (Git steps)
1. Create an account at https://github.com and note your **username**.
2. On GitHub click **New repository**, name it `gram-panchayat-management-system`, keep it empty (no README), click Create.
3. In the project folder (the one with this README) run:
```
git init
git add .
git commit -m "Gram Panchayat Management System - first version"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/gram-panchayat-management-system.git
git push -u origin main
```
4. Replace `YOUR_GITHUB_USERNAME` with your real username (here and in the table at the top of this README), then
   `git add README.md`, `git commit -m "Update README"`, `git push`.

The `.gitignore` file keeps the virtual environment, test database and secrets out of GitHub.

## 10. Troubleshooting
| Problem | Solution |
|---|---|
| `Access denied for user 'root'` | Wrong password in `DATABASE_URL`. Special characters must be URL-encoded (`@` = `%40`). |
| `Unknown database 'gram_panchayat'` | Create the database (Step 3). |
| `Can't connect to MySQL server` | Start the MySQL service (Windows: Services -> MySQL80 -> Start). |
| `ModuleNotFoundError` | Activate the virtual environment and run `pip install -r requirements.txt` again. |
| `cryptography` error with MySQL 8 | Run `pip install cryptography`. |
| Port 8000 already used | Start with `uvicorn app.main:app --port 8001` and open http://localhost:8001 |
| Login says "Failed to fetch" | The server is not running, or you opened `index.html` directly. Open http://localhost:8000 instead. |
| Marathi text shows as `???` | The database must use `utf8mb4` (Step 3) and `?charset=utf8mb4` must be in `DATABASE_URL`. |

## 11. Future scope
Real online payment gateway (UPI), SMS / WhatsApp reminders, Marathi font in PDF receipts, edit and delete buttons
on the screens (the API already supports them), React version of the frontend, Alembic migrations, mobile app.

## 12. Author
**Kiran Nitin Dhangar** - MCA Mini Project - GitHub: `YOUR_GITHUB_USERNAME`
