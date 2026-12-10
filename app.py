import os
from dotenv import load_dotenv
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash
)
from database import create_tables, get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash
import matplotlib.pyplot as plt

load_dotenv()

app = Flask(__name__)

# Secure Flask secret key from .env
app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise ValueError("SECRET_KEY is missing from .env file")

# Secure session settings
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("FLASK_ENV") == "production"
)

# Create database tables
create_tables()


@app.route("/")
def home():
    return redirect(url_for("login"))


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("Please fill in all the required fields.", "warning")
            return render_template("register.html")

        if len(username) < 3:
            flash("Username must contain at least 3 characters.", "warning")
            return render_template("register.html")

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "warning")
            return render_template("register.html")

        conn = None

        try:
            conn = get_db_connection()

            # Check whether email already exists
            existing_user = conn.execute(
                "SELECT id FROM users WHERE email = %s",
                (email,)
            ).fetchone()

            if existing_user:
                flash(
                    "This email is already registered. Please log in instead.",
                    "error"
                )
                return render_template("register.html")

            # Hash password before saving
            hashed_password = generate_password_hash(password)

            conn.execute(
                """INSERT INTO users (username, email, password)
                VALUES (%s, %s, %s)""",
                (username, email, hashed_password)
            )

            conn.commit()

            flash(
                "Your account has been created successfully! Please log in.",
                "success"
            )

            return redirect(url_for("login"))

        except Exception as error:
            if conn:
                conn.connection.rollback()

            if getattr(error, "pgcode", None) == "23505":
                flash(
                    "This email is already registered. Please log in instead.",
                    "error"
                )
            else:
                app.logger.exception("Registration failed")
                flash(
                    "Something went wrong. Please try again.",
                    "error"
                )

            return render_template("register.html")

        finally:
            if conn:
                conn.close()

    return render_template("register.html")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db_connection()

        try:
            user = conn.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            ).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))

        return "Invalid email or password!"

    return render_template("login.html")


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        total_income = conn.execute(
            """SELECT SUM(amount) AS total
            FROM transactions
            WHERE user_id = %s
            AND transaction_type = 'Income'""",
            (session["user_id"],)
        ).fetchone()["total"] or 0

        total_expenses = conn.execute(
            """SELECT SUM(amount) AS total
            FROM transactions
            WHERE user_id = %s
            AND transaction_type = 'Expense'""",
            (session["user_id"],)
        ).fetchone()["total"] or 0

        balance = total_income - total_expenses

    finally:
        conn.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        total_income=total_income,
        total_expenses=total_expenses,
        balance=balance
    )


# ---------------- ADD EXPENSE ----------------

@app.route("/add_expense", methods=["GET", "POST"])
def add_expense():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        amount = request.form["amount"]
        category = request.form["category"]
        description = request.form["description"]
        date = request.form["date"]

        conn = get_db_connection()

        try:
            conn.execute(
                """INSERT INTO transactions
                (user_id, amount, category, transaction_type,
                 description, date)
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (
                    session["user_id"],
                    amount,
                    category,
                    "Expense",
                    description,
                    date
                )
            )
            conn.commit()

        finally:
            conn.close()

        return render_template(
            "success.html",
            title="Expense Added Successfully!",
            message="Your expense has been recorded successfully.",
            action_url=url_for("view_expenses"),
            action_label="View Transactions"
        )

    return render_template("add_expense.html")


# ---------------- VIEW TRANSACTIONS ----------------

@app.route("/view_expenses")
def view_expenses():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        expenses = conn.execute(
            """SELECT * FROM transactions
            WHERE user_id = %s
            ORDER BY date DESC""",
            (session["user_id"],)
        ).fetchall()
    finally:
        conn.close()

    return render_template("view_expenses.html", expenses=expenses)


# ---------------- ADD INCOME ----------------

@app.route("/add_income", methods=["GET", "POST"])
def add_income():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        amount = request.form["amount"]
        category = request.form["category"]
        description = request.form["description"]
        date = request.form["date"]

        conn = get_db_connection()

        try:
            conn.execute(
                """INSERT INTO transactions
                (user_id, amount, category, transaction_type,
                 description, date)
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (
                    session["user_id"],
                    amount,
                    category,
                    "Income",
                    description,
                    date
                )
            )
            conn.commit()

        finally:
            conn.close()

        return render_template(
            "success.html",
            title="Income Added Successfully!",
            message="Your income has been recorded successfully.",
            action_url=url_for("view_expenses"),
            action_label="View Transactions"
        )

    return render_template("add_income.html")


# ---------------- MANAGE BUDGET ----------------

@app.route("/manage_budget", methods=["GET", "POST"])
def manage_budget():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        if request.method == "POST":
            monthly_limit = request.form["monthly_limit"]

            cursor = conn.execute(
                """UPDATE budgets
                SET monthly_limit = %s
                WHERE user_id = %s""",
                (monthly_limit, session["user_id"])
            )

            if cursor.rowcount == 0:
                conn.execute(
                    """INSERT INTO budgets
                    (user_id, monthly_limit)
                    VALUES (%s, %s)""",
                    (session["user_id"], monthly_limit)
                )

            conn.commit()

        budget = conn.execute(
            "SELECT * FROM budgets WHERE user_id = %s",
            (session["user_id"],)
        ).fetchone()

        monthly_expenses = conn.execute(
            """SELECT SUM(amount) AS total
            FROM transactions
            WHERE user_id = %s
            AND transaction_type = 'Expense'
            AND TO_CHAR(date::DATE, 'YYYY-MM') =
                TO_CHAR(CURRENT_DATE, 'YYYY-MM')""",
            (session["user_id"],)
        ).fetchone()["total"] or 0

        remaining_budget = 0

        if budget:
            remaining_budget = (
                budget["monthly_limit"] - monthly_expenses
            )

    finally:
        conn.close()

    return render_template(
        "manage_budget.html",
        budget=budget,
        monthly_expenses=monthly_expenses,
        remaining_budget=remaining_budget
    )


# ---------------- EXPENSE CHART ----------------

@app.route("/expense_chart")
def expense_chart():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        expenses = conn.execute(
            """SELECT category, SUM(amount) AS total
            FROM transactions
            WHERE user_id = %s
            AND transaction_type = 'Expense'
            GROUP BY category""",
            (session["user_id"],)
        ).fetchall()
    finally:
        conn.close()

    if not expenses:
        return "No expenses available to display."

    categories = [row["category"] for row in expenses]
    amounts = [row["total"] for row in expenses]

    plt.figure(figsize=(7, 7))
    plt.pie(amounts, labels=categories, autopct="%1.1f%%")
    plt.title("Expense Analysis by Category")
    plt.savefig("static/expense_chart.png")
    plt.close()

    return render_template("expense_chart.html")


# ---------------- MONTHLY REPORT ----------------

@app.route("/monthly_report")
def monthly_report():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        monthly_data = conn.execute(
            """SELECT TO_CHAR(date::DATE, 'YYYY-MM') AS month,
            SUM(amount) AS total
            FROM transactions
            WHERE user_id = %s
            AND transaction_type = 'Expense'
            GROUP BY TO_CHAR(date::DATE, 'YYYY-MM')
            ORDER BY month DESC""",
            (session["user_id"],)
        ).fetchall()

        category_data = conn.execute(
            """SELECT TO_CHAR(date::DATE, 'YYYY-MM') AS month,
            category,
            SUM(amount) AS total
            FROM transactions
            WHERE user_id = %s
            AND transaction_type = 'Expense'
            GROUP BY TO_CHAR(date::DATE, 'YYYY-MM'), category
            ORDER BY month DESC""",
            (session["user_id"],)
        ).fetchall()

    finally:
        conn.close()

    return render_template(
        "monthly_report.html",
        monthly_data=monthly_data,
        category_data=category_data
    )


# ---------------- EDIT TRANSACTION ----------------

@app.route("/edit_transaction/<int:transaction_id>",
           methods=["GET", "POST"])
def edit_transaction(transaction_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    transaction = conn.execute(
        """SELECT * FROM transactions
        WHERE id = %s AND user_id = %s""",
        (transaction_id, session["user_id"])
    ).fetchone()

    if not transaction:
        conn.close()
        return "Transaction not found!"

    if request.method == "POST":
        amount = request.form["amount"]
        category = request.form["category"]
        description = request.form["description"]
        date = request.form["date"]

        try:
            conn.execute(
                """UPDATE transactions
                SET amount = %s, category = %s,
                description = %s, date = %s
                WHERE id = %s AND user_id = %s""",
                (
                    amount,
                    category,
                    description,
                    date,
                    transaction_id,
                    session["user_id"]
                )
            )
            conn.commit()

        finally:
            conn.close()

        return redirect(url_for("view_expenses"))

    conn.close()

    return render_template(
        "edit_transaction.html",
        transaction=transaction
    )


# ---------------- DELETE TRANSACTION ----------------

@app.route("/delete_transaction/<int:transaction_id>",
           methods=["POST"])
def delete_transaction(transaction_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    try:
        conn.execute(
            """DELETE FROM transactions
            WHERE id = %s AND user_id = %s""",
            (transaction_id, session["user_id"])
        )
        conn.commit()

    finally:
        conn.close()

    return redirect(url_for("view_expenses"))


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=False)