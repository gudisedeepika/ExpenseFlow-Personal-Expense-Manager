# ExpenseFlow – Personal Expense & Budget Manager

## Project Overview
ExpenseFlow is a Python-based web application that helps users manage their personal finances by tracking income, expenses, and monthly budgets.

The application provides a simple dashboard to monitor financial activities and understand spending patterns.

## Features

- User Registration and Login
- Secure Password Hashing
- Personal Financial Dashboard
- Add Income and Expenses
- View Transaction History
- Edit and Delete Transactions
- Set and Manage Monthly Budgets
- Expense Analysis using Pie Charts
- Monthly Expense Reports
- Category-wise Expense Tracking

## Technologies Used

- **Programming Language:** Python
- **Backend:** Flask
- **Frontend:** HTML, CSS
- **Database:** SQLite
- **Data Analysis:** Pandas
- **Data Visualization:** Matplotlib
- **Development Environment:** Visual Studio Code

## Project Structure

```text
personal_Expense_Manager/
│
├── app.py
├── database.py
├── expenses.db
├── requirements.txt
│
├── templates/
│   ├── add_expense.html
│   ├── add_income.html
│   ├── dashboard.html
│   ├── login.html
│   ├── register.html
│   ├── manage_budget.html
│   ├── view_expenses.html
│   ├── expense_chart.html
│   ├── monthly_report.html
│   ├── edit_transaction.html
│   └── success.html
│
├── static/
│   ├── style.css
│   └── expense_chart.png
│
└── requirements.txt
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the Project Folder

```bash
cd personal_Expense_Manager
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows PowerShell:

```bash
venv\Scripts\Activate
```

### 5. Install Required Packages

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

```text
http://127.0.0.1:5000
```

## Project Objective

The objective of ExpenseFlow is to help individuals maintain better financial habits by recording transactions, setting budgets, and analyzing monthly spending.

## Future Enhancements

- Export financial reports to Excel and PDF.
- Add budget alerts and notifications.
- Add interactive financial charts.
- Improve financial insights and spending analysis.

## Author

Developed as a Python Full Stack Development Project.