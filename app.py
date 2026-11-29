import os
from flask import Flask, render_template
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
    return render_template("expenses.html")


@app.route("/add-expense")
def add_expense():
    return render_template("expense_form.html")


if __name__ == "__main__":
    app.run(debug=True)
