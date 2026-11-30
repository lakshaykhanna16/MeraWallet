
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
    return render_template("dashboard.html")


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
