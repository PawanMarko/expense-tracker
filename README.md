# Expense Tracker

A simple and user-friendly web application built with Flask to help users manage their personal income and expenses.

## Features

- Add income and expense transactions.
- Categorize transactions.
- View total income, total expenses, and remaining balance.
- Search transactions.
- Filter transactions by income or expense.
- Edit existing transactions.
- Delete transactions.

## Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML
- CSS

## Project Structure

```text
Expense-tracker/
│
├── app.py
├── instance/
├── static/
│   └── style.css
├── templates/
│   ├── index.html
│   └── edit.html
├── requirements.txt
└── README.md
```

## Installation and Setup

1. Clone this repository:

```bash
git clone https://github.com/PawanMarko/expense-tracker.git
```

2. Open the project folder:

```bash
cd expense-tracker
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate it on Windows:

```bash
.venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Run the application:

```bash
flask --app app run
```

7. Open your browser at:

```text
http://127.0.0.1:5000
```

## Purpose

This project was built as part of my Python and Flask development journey to practice backend development, database management, and building practical web applications.
