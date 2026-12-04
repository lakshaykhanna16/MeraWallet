# MeraWallet

MeraWallet is a personal money tracker. You log what you earn and what you spend, and it shows you your balance, how your income and spending compare month by month, and where the money is going.

I built it as my final project for Harvard's CS50x.

**Live:** https://merawallet.vercel.app/

## Features

- Sign up and log in with your own account (passwords are hashed with Werkzeug)
- Add, edit and delete income
- Add, edit and delete expenses
- Dashboard with your balance, total income and total expenses
- Bar chart of income vs expenses for the last 6 months
- Doughnut chart of spending by category
- Your five most recent expenses on the dashboard
- Every user sees only their own data
- Works on mobile as well as desktop

## Built with

- **Backend:** Python, Flask, Flask-SQLAlchemy
- **Database:** PostgreSQL, hosted on Neon
- **Frontend:** HTML, CSS, JavaScript, Chart.js
- **Hosting:** Vercel

## Running it locally

You'll need Python 3 and a PostgreSQL database. A free Neon database works fine.

```bash
git clone https://github.com/lakshaykhanna16/MeraWallet.git
cd MeraWallet
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
DATABASE_URL=your_postgresql_connection_string
SECRET_KEY=any_long_random_string
```

Start the server:

```bash
flask --app app run --debug
```

Then open http://127.0.0.1:5000 in your browser.

## Project structure

```text
MeraWallet/
├── app.py              # routes and app setup
├── models.py           # database models
├── extensions.py       # database setup
├── requirements.txt
├── templates/          # HTML pages
└── static/
    ├── css/
    └── js/
```

## Deployment

The live version runs on Vercel, with the database on Neon. `DATABASE_URL` and `SECRET_KEY` are set in the Vercel project settings, so no secrets are stored in the repo.

## What's next

- Monthly and yearly reports
- Budgets
- Export expenses to CSV
- Search and filters on the expenses page

## Author

**Lakshay Khanna** · [GitHub](https://github.com/lakshaykhanna16)

## License

See [LICENSE](LICENSE).

---

Built with Python, Flask, and a little financial motivation. 💸
