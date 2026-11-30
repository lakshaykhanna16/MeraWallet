import os
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import  check_password_hash
from werkzeug.security import generate_password_hash

from models import Expense, User
from extensions import db

from dotenv import load_dotenv
load_dotenv()

from functools import wraps

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


def login_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper


@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        # Find the user by email
        user = User.query.filter_by(email=email).first()

        # Check whether the user exists and password is correct
        if user and check_password_hash(user.password_hash, password):

            session["user_id"] = user.user_id
            session["user_name"] = user.name

            return redirect(url_for("dashboard"))

        return "Invalid email or password.", 401

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        # Get information from the form
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        # Check if the email already exists
        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "Email already registered. Please use another email.", 400

        # Convert password into a secure hash
        password_hash = generate_password_hash(password)

        # Create a new user
        new_user = User(
            name=name,
            email=email,
            password_hash=password_hash
        )

        # Save user in database
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/dashboard")
@login_required
def dashboard():

    # Get only this user's expenses
    expenses = Expense.query.filter_by(
        user_id=session["user_id"]
    ).all()

    # 1. Calculate total spending
    total_spent = Decimal("0.00")

    for expense in expenses:
        total_spent = total_spent + expense.amount

    # 2. Calculate this month's spending
    today = date.today()
    month_spent = Decimal("0.00")

    for expense in expenses:
        if expense.date.month == today.month and expense.date.year == today.year:
            month_spent = month_spent + expense.amount

    # 3. Count total expenses
    expense_count = len(expenses)

    # 4. Get the 5 most recent expenses
    recent_expenses = Expense.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Expense.date.desc()
    ).limit(5).all()

    # 5. Calculate spending by category
    category_totals = {}

    for expense in expenses:

        category = expense.category

        if category not in category_totals:
            category_totals[category] = Decimal("0.00")

        category_totals[category] = category_totals[category] + expense.amount

    # 6. Prepare category data for the chart
    category_labels = []
    category_amounts = []

    for category in category_totals:
        category_labels.append(category)
        category_amounts.append(float(category_totals[category]))

    # 7. Send everything to the dashboard HTML
    return render_template(
        "dashboard.html",
        total_spent=total_spent,
        month_spent=month_spent,
        expense_count=expense_count,
        recent_expenses=recent_expenses,
        category_labels=category_labels,
        category_amounts=category_amounts
    )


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

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
