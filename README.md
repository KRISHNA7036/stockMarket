# Stock Market Simulation (Flask)

A complete mini project that meets your given guidelines:

- **Frontend:** HTML, CSS, JavaScript (Bootstrap via CDN).
- **Backend:** Python (Flask).
- **Database:** SQLite by default (easily switch to MySQL/PostgreSQL).
- **Authentication:** Session-based with Flask-Login.
- **ML (Recommendations):** Personalized stock recommendations using:
  1) Sector affinity based on your trading history
  2) Simple collaborative filtering using cosine similarity on user holdings.

## Features

### Roles & Permissions
- **Admin:**
  - Approve new user registrations
  - CRUD on Users (create, edit, delete)
  - CRUD on Stocks (create, edit, delete)
  - View system stats on Admin Dashboard
  - Advance the price simulation clock
- **User:**
  - View market, stock details
  - Buy / Sell with virtual cash
  - Update profile
  - See personal dashboard with portfolio, P&L, recommendations
  - Optional: leave comments on stocks

### Auth
- Common login page for admin and users
- Sessions protect routes; role-based decorators enforce access

### CRUD
- Admin CRUD: Users & Stocks
- User limited CRUD: Profile + Comments

### Dashboards
- Admin Dashboard: user count, stock count, trades count, recent activity
- User Dashboard: holdings, transaction history, recommendations

### Registration & Approval
- New signups are **pending approval**
- Admin approves users from the Users page

### Access Control
- `@login_required` + `@roles_required('admin')` decorator
- Unauthorized users see a "Not Authorized" page

### Simulation
- Each stock has a simulated price that evolves via a random walk each time
  the market page is loaded or the admin "Advance simulation" button is pressed.

## Quick Start

1. **Create & activate a virtualenv** (recommended)
2. **Install deps**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Set environment variables (optional)** by creating a `.env` file:
   ```env
   FLASK_DEBUG=1
   SECRET_KEY=change-this
   DATABASE_URL=sqlite:///app.db
   ```
   - To use MySQL:
     `DATABASE_URL=mysql+pymysql://user:pass@localhost/stock_sim`
   - To use PostgreSQL:
     `DATABASE_URL=postgresql+psycopg2://user:pass@localhost/stock_sim`
4. **Initialize DB**:
   ```bash
   flask --app run.py db upgrade
   ```
   This runs migrations and seeds sample data.
5. **Run**:
   ```bash
   flask --app run.py run
   ```
6. **Login**
   - Admin: `admin@example.com` / password: `admin123`
   - A few demo users are pre-seeded and **approved**.
   - You can register a new user from the signup page; admin must approve it.

## Notes
- This is an educational mini-project. Do not use for real trading.
- For charts, we use Chart.js via CDN.
- Code is organized under `app/`.
