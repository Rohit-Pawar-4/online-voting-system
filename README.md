# 🗳️ Online Voting System
**MCA Project — Rohit Bhagwan Pawar | Semester II | 2025–2026**
Guided by Prof. Vaishnavi Joshi | MIBS, Nigdi, Pune

---

## 📌 Project Overview

A full-stack **secure online voting system** built with Python (Flask) and SQLite,
featuring real-time results, data analysis with Pandas & Matplotlib, and a
professional admin dashboard.

---

## 🚀 Quick Start (VS Code)

### 1. Open in VS Code
```
File → Open Folder → select `online_voting_system`
```

### 2. Create a virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```
http://127.0.0.1:5000
```

---

## 🔐 Login Credentials

| Role   | Email / Field      | Password  |
|--------|--------------------|-----------|
| Voter  | (register first)   | your own  |
| Admin  | (admin login page) | admin123  |

---

## 📁 Project Structure

```
online_voting_system/
│
├── app.py                    ← Main Flask application (all routes)
├── requirements.txt          ← Python dependencies
├── README.md                 ← This file
│
├── templates/                ← HTML pages (Jinja2)
│   ├── base.html             ← Shared layout (navbar, footer)
│   ├── login.html            ← Voter login page
│   ├── register.html         ← Voter registration page
│   ├── vote.html             ← Voting page (select candidate)
│   ├── results.html          ← Live results with charts
│   ├── admin_login.html      ← Admin login
│   └── admin.html            ← Admin dashboard (full control)
│
├── static/
│   └── css/
│       └── style.css         ← All styling
│
├── data/
│   └── votes.db              ← SQLite database (auto-created)
│
└── analysis/
    ├── analyze.py            ← Run independently for charts + CSV export
    └── output/               ← Generated charts and CSV (auto-created)
        ├── bar_chart.png
        ├── pie_chart.png
        ├── participation.png
        ├── results.csv
        └── voters.csv
```

---

## ✨ Features

### Voter
- Register with name, email, voter ID, and password
- Secure login (SHA-256 password hashing)
- Cast vote (one vote per voter, enforced in DB)
- View live results with bar and pie charts

### Admin Dashboard (`/admin`)
- View total voters, votes cast, and turnout %
- Candidate vote share (pie chart)
- Voter participation (bar chart)
- Add / remove candidates
- View all registered voters with voted/not-voted status
- Reset all votes (danger zone)

### Data Analysis (`analysis/analyze.py`)
- Run independently from the Flask app
- Generates: bar chart, pie chart, participation chart
- Exports: `results.csv`, `voters.csv`
- Prints election summary in terminal

---

## 🛠️ Technology Stack

| Layer         | Technology                         |
|---------------|------------------------------------|
| Frontend      | HTML5, CSS3, Chart.js              |
| Backend       | Python 3, Flask                    |
| Database      | SQLite (via Python sqlite3)        |
| Data Analysis | Pandas, Matplotlib                 |
| Templating    | Jinja2 (built into Flask)          |
| Auth Security | SHA-256 password hashing           |

---

## 📊 Data Analysis Module

Run the analysis script after some votes have been cast:

```bash
python analysis/analyze.py
```

This generates:
- **bar_chart.png** — vote counts per candidate
- **pie_chart.png** — vote percentage distribution
- **participation.png** — voted vs not-voted breakdown
- **results.csv** — full candidate results with percentages
- **voters.csv** — voter list with status

These files are saved to `analysis/output/`.

---

## 🗃️ Database Schema

```sql
voters (id, name, email, voter_id, password, has_voted, voted_at)
candidates (id, name, party, symbol, bio)
votes (id, voter_id, candidate_id, voted_at)
```

---

## 🔒 Security Features

- SHA-256 password hashing (no plain-text passwords stored)
- Single-vote enforcement at database level
- Session-based authentication
- Admin route protection with decorator
- Confirmation dialogs before irreversible actions

---

## 📝 How to Demo (For Viva / Presentation)

1. Open terminal → `python app.py`
2. Browser → `http://127.0.0.1:5000`
3. Register 2–3 voter accounts
4. Log in as each voter and cast votes
5. View `/results` to see live charts
6. Go to Admin → login with `admin123`
7. Show dashboard stats, charts, voter table
8. Run `python analysis/analyze.py` to show terminal output + generate files
9. Open `analysis/output/` to show the generated PNG charts and CSV files

---

## 👤 Author

**Rohit Bhagwan Pawar**
MCA I — Semester II | Roll No: 2202549
Email: rohitpawar9407@gmail.com

**Guide:** Prof. Vaishnavi Joshi
P.E. Society's Modern Institute of Business Studies (Autonomous)
Nigdi, Pune — 411044
