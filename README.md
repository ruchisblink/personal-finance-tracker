# 💰 Personal Finance Tracker

**Author:** Pasupula Ruchitha Nevas  
**Stack:** Python, Flask, SQLite, Pandas, HTML/CSS/JavaScript, Chart.js

## Overview
A full-stack personal finance web application to track income and expenses,
visualize spending patterns, and monitor budget vs actual spending per category.

## Features
- ✅ Add income & expense transactions manually
- ✅ Spending breakdown by category (doughnut chart)
- ✅ Daily spending trend (line chart)
- ✅ Budget vs actual progress bars (color-coded alerts)
- ✅ Monthly KPIs — income, expenses, net savings %
- ✅ Delete transactions
- ✅ Month filter — view any month's data
- ✅ SQLite database — data persists across sessions

## Tech Stack
| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite (via Python sqlite3) |
| Data handling | Pandas (analysis), NumPy |
| Frontend | HTML, CSS, JavaScript |
| Charts | Chart.js |

## How to Run

```bash
# 1. Clone the repo
git clone https://github.com/ruchisblink/personal-finance-tracker.git
cd personal-finance-tracker

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py

# 5. Open in browser
# http://127.0.0.1:5000
```

## Project Structure
```
personal-finance-tracker/
│
├── app.py              ← Flask backend + SQLite + REST APIs
├── requirements.txt    ← Python dependencies
├── finance.db          ← SQLite database (auto-created on first run)
├── README.md
└── templates/
    └── index.html      ← Frontend (HTML + CSS + JS + Chart.js)
```

## Key Concepts Used
- RESTful API design with Flask
- SQLite database design & SQL queries
- Aggregations & GROUP BY for monthly summaries
- Dynamic chart rendering with Chart.js
- Budget tracking with color-coded progress indicators
- Responsive single-page UI