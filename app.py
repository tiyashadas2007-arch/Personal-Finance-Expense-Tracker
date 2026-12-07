import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_connection

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

@app.route("/")
def home():
    return "Personal Finance & Expense Tracker"

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
                (name, email, hashed_password)
            )
            conn.commit()
            flash("Registration successful! Please login.")
            return redirect(url_for("login"))

        except Exception:
            conn.rollback()
            flash("Email already exists or registration failed.")

        finally:
            cursor.close()
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/dashboard")

def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN type = 'Income' THEN amount ELSE 0 END), 0) AS income,
            COALESCE(SUM(CASE WHEN type = 'Expense' THEN amount ELSE 0 END), 0) AS expense
        FROM transactions
        WHERE user_id = %s
    """, (session["user_id"],))

    totals = cursor.fetchone()

    cursor.execute("""
        SELECT * FROM transactions
        WHERE user_id = %s
        ORDER BY transaction_date DESC
    """, (session["user_id"],))

    transactions = cursor.fetchall()
        # Expense Category Data for Pie Chart
    cursor.execute("""
        SELECT category, SUM(amount) AS total
        FROM transactions
        WHERE user_id = %s
        AND type = 'Expense'
        GROUP BY category
    """, (session["user_id"],))

    category_data = cursor.fetchall()

    category_labels = [row["category"] for row in category_data]
    category_amounts = [float(row["total"]) for row in category_data]

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) AS monthly_expense
        FROM transactions
        WHERE user_id = %s
        AND type = 'Expense'
        AND MONTH(transaction_date) = MONTH(CURDATE())
        AND YEAR(transaction_date) = YEAR(CURDATE())
    """, (session["user_id"],))

    monthly_expense = float(cursor.fetchone()["monthly_expense"])

    cursor.execute("""
        SELECT budget_amount FROM budgets
        WHERE user_id = %s
        AND month = MONTH(CURDATE())
        AND year = YEAR(CURDATE())
    """, (session["user_id"],))

    budget_data = cursor.fetchone()

    if budget_data:
        monthly_budget = float(budget_data["budget_amount"])
    else:
        monthly_budget = 0

    remaining_budget = monthly_budget - monthly_expense

    cursor.close()
    conn.close()

    balance = float(totals["income"]) - float(totals["expense"])

    return render_template(
        "dashboard.html",
        name=session["user_name"],
        income=float(totals["income"]),
        expense=float(totals["expense"]),
        balance=balance,
        transactions=transactions,
        monthly_budget=monthly_budget,
        monthly_expense=monthly_expense,
        remaining_budget=remaining_budget,
        category_labels=category_labels,
        category_amounts=category_amounts
    )


@app.route("/add_transaction", methods=["GET", "POST"])
def add_transaction():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        transaction_type = request.form["type"]
        category = request.form["category"]
        amount = request.form["amount"]
        description = request.form["description"]
        transaction_date = request.form["transaction_date"]

        try:
            amount = float(amount)

            if amount <= 0:
                flash("Amount must be greater than zero.")
                return redirect(url_for("add_transaction"))

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                """INSERT INTO transactions
                (user_id, type, category, amount, description, transaction_date)
                VALUES (%s, %s, %s, %s, %s, %s)""",
                (
                    session["user_id"],
                    transaction_type,
                    category,
                    amount,
                    description,
                    transaction_date
                )
            )

            conn.commit()
            flash("Transaction added successfully!")
            return redirect(url_for("dashboard"))

        except Exception as e:
            flash("Could not add transaction.")

        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals() and conn.is_connected():
                conn.close()

    return render_template("add_transaction.html")
@app.route("/delete_transaction/<int:transaction_id>")
def delete_transaction(transaction_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM transactions WHERE id = %s AND user_id = %s",
        (transaction_id, session["user_id"])
    )

    conn.commit()
    cursor.close()
    conn.close()

    flash("Transaction deleted successfully!")
    return redirect(url_for("dashboard"))
@app.route("/search", methods=["GET", "POST"])
def search():
    if "user_id" not in session:
        return redirect(url_for("login"))

    results = []

    if request.method == "POST":
        keyword = request.form["keyword"]

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM transactions
            WHERE user_id = %s
            AND (
                category LIKE %s
                OR description LIKE %s
                OR type LIKE %s
            )
            ORDER BY transaction_date DESC
        """, (
            session["user_id"],
            "%" + keyword + "%",
            "%" + keyword + "%",
            "%" + keyword + "%"
        ))

        results = cursor.fetchall()
        cursor.close()
        conn.close()

    return render_template("search.html", results=results)

@app.route("/set_budget", methods=["GET", "POST"])
def set_budget():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        month = request.form["month"]
        year = request.form["year"]
        budget_amount = request.form["budget_amount"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO budgets (user_id, month, year, budget_amount)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            budget_amount = VALUES(budget_amount)
        """, (session["user_id"], month, year, budget_amount))

        conn.commit()
        cursor.close()
        conn.close()

        flash("Monthly budget saved successfully!")
        return redirect(url_for("dashboard"))

    return render_template("budget.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)