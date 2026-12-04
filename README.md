# MeraWallet

![MeraWallet Thumbnail](assets/thumbnail.png)

#### Video Demo: https://www.youtube.com/watch?v=Hl2mQmRU_cY

#### Live App: https://merawallet.vercel.app/

#### Description:

MeraWallet is a web application for tracking personal finances. You record the money you earn and the money you spend, and MeraWallet shows your current balance, compares your total income with your total expenses, and breaks your spending down by category. *Mera* means "my" in Hindi, so the name simply means "my wallet". All amounts are shown in Indian rupees (₹).

I built MeraWallet as my final project for **CS50x**, Harvard University's Introduction to Computer Science. The goal was a simple tool that quickly answers two questions: *how much money do I have left?* and *where is it going?*

The backend is written in Python with Flask, and the data lives in a PostgreSQL database hosted on Neon. The pages are server-rendered with Jinja templates, styled with plain CSS, and the charts are drawn with Chart.js. The live version is deployed on Vercel.

## Features

- **Accounts:** register with a name, email and password, then log in. Passwords are hashed with Werkzeug and are never stored as plain text.
- **Income and expenses:** add, edit and delete entries. Each entry has a title, amount, category, date and an optional description.
- **Categories:** expenses can be Food, Travel, Shopping, Bills or Other. Income can be Salary, Pocket Money, Freelancing, Scholarship, Gift, Investment or Other.
- **Dashboard:** shows your balance (total income minus total expenses), your total income, your total expenses and how many expenses you have recorded.
- **Charts:** a bar chart of total income against total expenses, and a doughnut chart of spending by category.
- **Recent expenses:** your five most recent expenses appear on the dashboard, with a link to the full list.
- **Search:** find income or expenses by title. The search ignores case and matches part of a title, so searching for `rent` also finds "House Rent".
- **Private data:** each user can see, edit and delete only their own entries.
- **Responsive layout:** works on phones as well as on desktops.

## Built With

| Technology | Purpose |
|---|---|
| Python, Flask | Backend and routing |
| Flask-SQLAlchemy | Database models and queries |
| PostgreSQL (Neon) | Cloud database |
| Jinja, HTML, CSS | Pages and styling |
| JavaScript, Chart.js | Password toggle and charts |
| Werkzeug | Password hashing |
| Vercel | Hosting |

## Project Files

```text
MeraWallet/
├── app.py                  # Flask app: configuration and all routes
├── models.py               # User, Expense and Income database models
├── extensions.py           # Shared SQLAlchemy object
├── requirements.txt        # Python packages
├── assets/                 # README thumbnail
├── templates/              # Jinja HTML pages
└── static/
    ├── css/                # Stylesheets
    └── js/main.js          # Show/hide password button
```

### `app.py`

This is the main Flask application. It loads `DATABASE_URL` and `SECRET_KEY` from the environment, connects the database, and defines every route:

| Route | What it does |
|---|---|
| `/` | Login page. Checks the email and password, then stores the user's ID and name in the session. |
| `/register` | Creates a new account after checking that the email is not already registered. |
| `/dashboard` | Calculates total income, total expenses, the balance and per-category totals, loads the five most recent expenses, and passes it all to the dashboard. |
| `/expenses`, `/income` | List the user's entries, newest first. An optional `?q=` parameter filters them by title. |
| `/add-expense`, `/add-income` | Show an empty form and save a new entry. |
| `/edit-expense/<id>`, `/edit-income/<id>` | Load an existing entry into the form and save the changes. |
| `/delete-expense/<id>`, `/delete-income/<id>` | Delete an entry. These routes accept POST requests only. |
| `/logout` | Clears the session and returns to the login page. |

`app.py` also defines a `login_required` decorator that sends anyone who is not logged in back to the login page. Every route except login and registration uses it.

All form input is checked on the server. A title cannot be empty, an amount must be a positive number, and a date must be valid. If anything is wrong, the user sees an error message instead of the app crashing.

### `models.py`

This file defines the three database tables as Flask-SQLAlchemy models:

- **`User`** stores a name, a unique email and a password hash.
- **`Expense`** stores a title, amount, category, date, optional description, and the `user_id` of its owner.
- **`Income`** has the same fields as `Expense`, in its own table.

### `extensions.py`

This file creates the shared `db` object. It lives in its own file so that `app.py` and `models.py` can both import it without importing each other, which would cause a circular import error.

### `templates/`

- **`base.html`:** the shared layout that every page extends. It holds the `<head>`, the main stylesheet, and blocks for page-specific CSS and JavaScript.
- **`login.html`, `register.html`:** the login and sign-up forms.
- **`dashboard.html`:** the summary cards, the two Chart.js charts and the recent expenses table.
- **`expenses.html`, `income.html`:** tables of all entries, each with a search box and edit and delete buttons. Deleting asks for confirmation first.
- **`expense_form.html`, `income_form.html`:** the forms for adding and editing entries. When editing, the form is pre-filled with the existing values.

### `static/`

- **`css/style.css`:** the main stylesheet, covering the sidebar, the dashboard cards, the tables, buttons and colours.
- **`css/login.css`:** styles for the login and registration pages.
- **`css/income-expenses.css`:** styles for the income and expenses lists.
- **`css/income-expenses_form.css`:** styles for the add and edit forms.
- **`js/main.js`:** adds the Show/Hide button to the password field on the login page.

Each stylesheet includes a media query that adjusts the layout for small screens.

### `requirements.txt`

This file lists the Python packages the app needs: Flask, Flask-SQLAlchemy, `psycopg` (the PostgreSQL driver) and `python-dotenv` (which reads the `.env` file). Werkzeug is installed automatically with Flask.

## Design Choices

**PostgreSQL instead of SQLite.** CS50 uses SQLite, which keeps the whole database in a single file. On Vercel, files written by the app are not kept between requests, so a SQLite database would lose its data. A hosted PostgreSQL database on Neon keeps the data safe, and the same code runs locally and in production; only `DATABASE_URL` changes.

**Flask-SQLAlchemy instead of raw SQL.** CS50 Finance writes SQL by hand with `db.execute`. With Flask-SQLAlchemy each table is a Python class, and a query like `Expense.query.filter_by(user_id=...)` reads almost like English. Values are passed to the database safely, which protects against SQL injection.

**`Decimal` for money.** Amounts are stored as `Numeric(10, 2)` and handled in Python as `Decimal`, not `float`. Floats cannot represent many decimal values exactly (`0.1 + 0.2` gives `0.30000000000000004`), so totals built from them can drift. Amounts are converted to `float` only when they are passed to Chart.js, which just draws them.

**Separate tables for income and expenses.** The alternative was a single `transactions` table with a column saying whether each row is income or an expense. I chose two tables because it keeps every query simple, and because income and expenses use different category lists.

**Each user sees only their own data.** Every query filters by the `user_id` stored in the session, including the edit and delete routes, which look up entries by both their ID and the user's ID. Changing the number in a URL like `/edit-expense/12` therefore cannot open someone else's entry. It just redirects back to the list.

**Deleting with POST.** The delete buttons are small forms that send a POST request instead of plain links. A GET request should never change data, because browsers can prefetch links and links are easy to click by accident. A confirmation pop-up adds a second safeguard.

**One template for adding and editing.** Income and expenses each have a single form template. The route passes `None` when adding and the existing entry when editing, and the template fills in the fields only if there is an entry. This avoids two nearly identical pages that would have to be kept in sync.

**Search through the URL.** The search form uses GET, so the search term appears in the URL (for example `/expenses?q=rent`). Refreshing the page and the back button keep working, and a search can be bookmarked. The query uses `ILIKE`, so matching ignores case.

**Lowercase emails.** Emails are trimmed and converted to lowercase both at registration and at login, so `Name@Gmail.com` and `name@gmail.com` are treated as the same account.

## Running Locally

You need Python 3 and a PostgreSQL database. A free Neon database works.

1. Clone the repository:

   ```bash
   git clone https://github.com/lakshaykhanna16/MeraWallet.git
   cd MeraWallet
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root:

   ```env
   DATABASE_URL=your_postgresql_connection_string
   SECRET_KEY=any_long_random_string
   ```

5. Create the database tables (needed only once for a new database):

   ```bash
   flask --app app shell
   ```

   Then, inside the shell:

   ```python
   db.create_all()
   exit()
   ```

6. Start the server:

   ```bash
   flask --app app run --debug
   ```

   Then open http://127.0.0.1:5000 in your browser.

## Deployment

The live app runs on Vercel, with the database on Neon. `DATABASE_URL` and `SECRET_KEY` are set as environment variables in the Vercel project settings, so no secrets are stored in the repository. Every merge into `main` triggers a new deployment.

## Future Improvements

- Show error messages on the form itself (using Flask's `flash`) instead of on a separate plain-text page.
- Add a month-by-month chart of income and expenses.
- Let users set a monthly budget for each category.
- Filter entries by category or date range.
- Export entries to a CSV file.

## Acknowledgements

- [CS50x](https://cs50.harvard.edu/x/) by Harvard University, for the course this project completes.
- [Chart.js](https://www.chartjs.org/), for the dashboard charts.
- This README was written with help from Claude, an AI assistant by Anthropic.

## Author

**Lakshay Khanna** · [GitHub](https://github.com/lakshaykhanna16)

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
