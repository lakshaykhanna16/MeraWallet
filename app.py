
import os
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Flask, render_template, request, redirect, url_for
from dotenv import load_dotenv

from extensions import db
from models import Expense

load_dotenv()

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


@app.route("/")
def login():
    return render_template("login.html")



@app.route("/dashboard")
def dashboard():

    # Get all expenses from the database
    expenses = Expense.query.all()

    # Calculate total spending
    total_spent = 0

    for expense in expenses:
        total_spent += expense.amount

    # Count expenses
    expense_count = len(expenses)

    # Calculate this month's spending
    today = date.today()
    month_spent = 0

    for expense in expenses:
        if expense.date.month == today.month and expense.date.year == today.year:
            month_spent += expense.amount

    # Get the 5 most recent expenses
    recent_expenses = Expense.query.order_by(
        Expense.date.desc()
    ).limit(5).all()

    # Calculate spending by category
    category_totals = {}

    for expense in expenses:
        category = expense.category

        if category in category_totals:
            category_totals[category] += expense.amount
        else:
            category_totals[category] = expense.amount
            
        # Prepare data for the chart
        category_labels = []
        category_amounts = []

        for category, amount in category_totals.items():
            category_labels.append(category)
            category_amounts.append(float(amount))

    return render_template(
        "dashboard.html",
        total_spent=total_spent,
        expense_count=expense_count,
        month_spent=month_spent,
        recent_expenses=recent_expenses,
        category_totals=category_totals,
        
        category_labels=category_labels,
        category_amounts=category_amounts
    )



@app.route("/expenses")
def expenses():
    all_expenses = Expense.query.order_by(Expense.date.desc()).all()
    return render_template("expenses.html", expenses=all_expenses)


@app.route("/add-expense", methods=["GET", "POST"])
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
                description=description
            )

            db.session.add(expense)
            db.session.commit()

            return redirect(url_for("expenses"))

        except (ValueError, InvalidOperation):
            db.session.rollback()
            return "Invalid amount or date. Please go back and try again.", 400

    return render_template("expense_form.html", expense=None)


@app.route("/edit-expense/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    expense = db.session.get(Expense, expense_id)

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
def delete_expense(expense_id):
    expense = db.session.get(Expense, expense_id)

    if expense:
        db.session.delete(expense)
        db.session.commit()

    return redirect(url_for("expenses"))


if __name__ == "__main__":
    app.run(debug=True)
