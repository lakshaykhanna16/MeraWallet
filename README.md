# MeraWallet

A simple, personal expense tracker built to help you manage your money, track your spending, and understand where your money goes.

**Live Demo:** https://merawallet.vercel.app/

Developed as the final project for **Harvard's CS50x: Introduction to Computer Science**.

## Features

- **User Authentication** – Create an account and securely log in.
- **Password Security** – Passwords are hashed using Werkzeug before being stored.
- **Personal Dashboard** – View your total spending, current month's expenses, and total number of transactions.
- **Expense Management** – Add, view, edit, and delete expenses.
- **Spending Analytics** – Visualize your spending by category using interactive doughnut charts.
- **Recent Transactions** – Quickly view your five most recent expenses.
- **User-specific Data** – Each user can access and manage only their own expenses.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| Flask-SQLAlchemy | Database ORM |
| PostgreSQL | Database |
| Neon | Cloud database hosting |
| HTML | Page structure |
| CSS | Styling and layout |
| JavaScript | Frontend interactions |
| Chart.js | Spending visualizations |
| Vercel | Deployment |

## Getting Started

Follow these steps to run MeraWallet locally.

### 1. Clone the repository

```bash
git clone https://github.com/lakshaykhanna16/MeraWallet.git
cd MeraWallet
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the root directory:

```env
DATABASE_URL=your_postgresql_database_url
SECRET_KEY=your_secret_key
```

- `DATABASE_URL`: Your PostgreSQL connection string.
- `SECRET_KEY`: A secret key used by Flask to secure sessions.

Make sure you never commit your actual `.env` file or expose your secret keys publicly.

### 5. Run the application

```bash
flask --app app run --debug
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Project Structure

```text
MeraWallet/
│
├── app.py
├── models.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── expenses.html
│   └── expense_form.html
│
└── static/
    └── css/
```

## Database

MeraWallet uses PostgreSQL for storing user accounts and expense records.

The database is hosted on **Neon**, allowing the application to use a cloud-based PostgreSQL database.

Flask-SQLAlchemy is used to interact with the database through Python models.

## Deployment

The application is deployed on **Vercel** and uses **Neon PostgreSQL** for database hosting.

Environment variables are configured through the Vercel project settings rather than being stored in the source code.

**Live Application:** https://merawallet.vercel.app/

## Future Improvements

Some ideas for future development:

- Monthly and yearly spending reports
- Budget setting and tracking
- Export expenses to CSV
- Improved filtering and search
- More detailed spending analytics

## Author

**Lakshay Khanna**

- GitHub: [@lakshaykhanna16](https://github.com/lakshaykhanna16)
- Project Repository: [MeraWallet](https://github.com/lakshaykhanna16/MeraWallet)

---

Built with Python, Flask, and a little financial motivation. 💸