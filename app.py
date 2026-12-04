
import os
from datetime import date
from decimal import Decimal, InvalidOperation
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash, generate_password_hash
from dotenv import load_dotenv

from models import Expense, Income, User
from extensions import db

load_dotenv()

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


# Protect routes that require a logged-in user
def login_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper


# -------------------------
# LOGIN AND REGISTRATION
# -------------------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):

            session["user_id"] = user.user_id
            session["user_name"] = user.name

            return redirect(url_for("dashboard"))

        return "Invalid email or password.", 401

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "Email already registered. Please use another email.", 400

        password_hash = generate_password_hash(password)

        new_user = User(
            name=name,
            email=email,
            password_hash=password_hash
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")


# -------------------------
# DASHBOARD
# -------------------------

@app.route("/dashboard")
@login_required
def dashboard():

    user_id = session["user_id"]

    # Get this user's expenses
    expenses = Expense.query.filter_by(
        user_id=user_id
    ).all()

    # Get this user's income
    incomes = Income.query.filter_by(
        user_id=user_id
    ).all()

    # Calculate total expenses
    total_spent = sum(
        (expense.amount for expense in expenses),
        Decimal("0.00")
    )

    # Calculate total income
    total_income = sum(
        (income.amount for income in incomes),
        Decimal("0.00")
    )

    remaining_balance = total_income - total_spent
    expense_count = len(expenses)

    # ----- LAST 6 MONTHS (for the bar chart) -----

    # Make the month names, oldest first, e.g. ["Jul 2026", ..., "Dec 2026"]
    today = date.today()
    year = today.year
    month = today.month

    month_labels = []

    for i in range(6):
        month_labels.insert(0, date(year, month, 1).strftime("%b %Y"))

        # go back one month
        month = month - 1

        if month == 0:
            month = 12
            year = year - 1

    # Every month starts at 0
    income_by_month = {}
    spent_by_month = {}

    for label in month_labels:
        income_by_month[label] = 0
        spent_by_month[label] = 0

    # Add each income to its month (older months are skipped)
    for income in incomes:
        label = income.date.strftime("%b %Y")

        if label in income_by_month:
            income_by_month[label] += float(income.amount)

    # Add each expense to its month (older months are skipped)
    for expense in expenses:
        label = expense.date.strftime("%b %Y")

        if label in spent_by_month:
            spent_by_month[label] += float(expense.amount)

    month_income_amounts = list(income_by_month.values())
    month_spent_amounts = list(spent_by_month.values())

    # Get five most recent expenses
    recent_expenses = Expense.query.filter_by(
        user_id=user_id
    ).order_by(
        Expense.date.desc()
    ).limit(5).all()

    # Calculate spending by category
    category_totals = {}

    for expense in expenses:

        category = expense.category

        if category not in category_totals:
            category_totals[category] = Decimal("0.00")

        category_totals[category] += expense.amount

    # Prepare category chart data
    category_labels = list(category_totals.keys())

    category_amounts = [
        float(amount) for amount in category_totals.values()
    ]

    return render_template(
        "dashboard.html",
        total_income=total_income,
        total_spent=total_spent,
        remaining_balance=remaining_balance,
        expense_count=expense_count,
        recent_expenses=recent_expenses,
        category_labels=category_labels,
        category_amounts=category_amounts,
        month_labels=month_labels,
        month_income_amounts=month_income_amounts,
        month_spent_amounts=month_spent_amounts
    )


# -------------------------
# EXPENSES
# -------------------------

@app.route("/expenses")
@login_required
def expenses():

    all_expenses = Expense.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Expense.date.desc()
    ).all()

    return render_template("expenses.html", expenses=all_expenses)


@app.route("/add-expense", methods=["GET", "POST"])
@login_required
def add_expense():

    if request.method == "POST":
        try:
            title = request.form["title"].strip()
            amount = Decimal(request.form["amount"])
            category = request.form["category"]
            expense_date = date.fromisoformat(request.form["date"])
            description = request.form.get("description", "").strip()

            if not title or amount <= 0:
                return "Invalid expense details. Please go back and try again.", 400

            expense = Expense(
                title=title,
                amount=amount,
                category=category,
                date=expense_date,
                description=description,
                user_id=session["user_id"]
            )

            db.session.add(expense)
            db.session.commit()

            return redirect(url_for("expenses"))

        except (ValueError, InvalidOperation):
            db.session.rollback()
            return "Invalid amount or date. Please go back and try again.", 400

    return render_template("expense_form.html", expense=None)


@app.route("/edit-expense/<int:expense_id>", methods=["GET", "POST"])
@login_required
def edit_expense(expense_id):

    expense = Expense.query.filter_by(
        expense_id=expense_id,
        user_id=session["user_id"]
    ).first()

    if not expense:
        return redirect(url_for("expenses"))

    if request.method == "POST":
        try:
            title = request.form["title"].strip()
            amount = Decimal(request.form["amount"])
            category = request.form["category"]
            expense_date = date.fromisoformat(request.form["date"])
            description = request.form.get("description", "").strip()

            if not title or amount <= 0:
                return "Invalid expense details. Please go back and try again.", 400

            expense.title = title
            expense.amount = amount
            expense.category = category
            expense.date = expense_date
            expense.description = description

            db.session.commit()

            return redirect(url_for("expenses"))

        except (ValueError, InvalidOperation):
            db.session.rollback()
            return "Invalid amount or date. Please go back and try again.", 400

    return render_template("expense_form.html", expense=expense)


@app.route("/delete-expense/<int:expense_id>", methods=["POST"])
@login_required
def delete_expense(expense_id):

    expense = Expense.query.filter_by(
        expense_id=expense_id,
        user_id=session["user_id"]
    ).first()

    if expense:
        db.session.delete(expense)
        db.session.commit()

    return redirect(url_for("expenses"))


# -------------------------
# INCOME
# -------------------------

@app.route("/income")
@login_required
def income():

    all_income = Income.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Income.date.desc()
    ).all()

    return render_template("income.html", incomes=all_income)


@app.route("/add-income", methods=["GET", "POST"])
@login_required
def add_income():

    if request.method == "POST":
        try:
            title = request.form["title"].strip()
            amount = Decimal(request.form["amount"])
            category = request.form["category"]
            income_date = date.fromisoformat(request.form["date"])
            description = request.form.get("description", "").strip()

            if not title or amount <= 0:
                return "Invalid income details. Please go back and try again.", 400

            new_income = Income(
                title=title,
                amount=amount,
                category=category,
                date=income_date,
                description=description,
                user_id=session["user_id"]
            )

            db.session.add(new_income)
            db.session.commit()

            return redirect(url_for("income"))

        except (ValueError, InvalidOperation):
            db.session.rollback()
            return "Invalid amount or date. Please go back and try again.", 400

    return render_template("income_form.html", income=None)


@app.route("/edit-income/<int:income_id>", methods=["GET", "POST"])
@login_required
def edit_income(income_id):

    income_record = Income.query.filter_by(
        income_id=income_id,
        user_id=session["user_id"]
    ).first()

    if not income_record:
        return redirect(url_for("income"))

    if request.method == "POST":
        try:
            title = request.form["title"].strip()
            amount = Decimal(request.form["amount"])
            category = request.form["category"]
            income_date = date.fromisoformat(request.form["date"])
            description = request.form.get("description", "").strip()

            if not title or amount <= 0:
                return "Invalid income details. Please go back and try again.", 400

            income_record.title = title
            income_record.amount = amount
            income_record.category = category
            income_record.date = income_date
            income_record.description = description

            db.session.commit()

            return redirect(url_for("income"))

        except (ValueError, InvalidOperation):
            db.session.rollback()
            return "Invalid amount or date. Please go back and try again.", 400

    return render_template("income_form.html", income=income_record)


@app.route("/delete-income/<int:income_id>", methods=["POST"])
@login_required
def delete_income(income_id):

    income_record = Income.query.filter_by(
        income_id=income_id,
        user_id=session["user_id"]
    ).first()

    if income_record:
        db.session.delete(income_record)
        db.session.commit()

    return redirect(url_for("income"))


# -------------------------
# LOGOUT
# -------------------------

@app.route("/logout")
@login_required
def logout():

    session.clear()

    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
