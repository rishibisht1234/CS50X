import os
import sqlite3
from datetime import date, datetime
from functools import wraps

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
app.config["DATABASE"] = os.path.join(app.instance_path, "finance.db")


DEFAULT_CATEGORIES = [
    ("Salary", "income"),
    ("Gift", "income"),
    ("Other Income", "income"),
    ("Food", "expense"),
    ("Transport", "expense"),
    ("Housing", "expense"),
    ("Bills", "expense"),
    ("Entertainment", "expense"),
    ("Health", "expense"),
    ("Education", "expense"),
    ("Savings", "expense"),
]


def get_db():
    if "db" not in g:
        os.makedirs(app.instance_path, exist_ok=True)
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with app.open_resource("schema.sql") as schema:
        db.executescript(schema.read().decode("utf8"))
    db.commit()


@app.cli.command("init-db")
def init_db_command():
    init_db()
    print("Initialized the database.")


def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


@app.before_request
def load_logged_in_user():
    g.user = current_user()


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(**kwargs)

    return wrapped_view


def create_default_categories(user_id):
    db = get_db()
    db.executemany(
        "INSERT INTO categories (user_id, name, type) VALUES (?, ?, ?)",
        [(user_id, name, category_type) for name, category_type in DEFAULT_CATEGORIES],
    )
    db.commit()


def parse_amount(raw_amount):
    try:
        amount = round(float(raw_amount), 2)
    except (TypeError, ValueError):
        return None
    if amount <= 0:
        return None
    return amount


def parse_transaction_date(raw_date):
    if not raw_date:
        return date.today().isoformat()
    try:
        return datetime.strptime(raw_date, "%Y-%m-%d").date().isoformat()
    except ValueError:
        return None


def user_categories(category_type=None):
    sql = "SELECT * FROM categories WHERE user_id = ?"
    params = [g.user["id"]]
    if category_type:
        sql += " AND type = ?"
        params.append(category_type)
    sql += " ORDER BY type, name"
    return get_db().execute(sql, params).fetchall()


@app.route("/")
@login_required
def dashboard():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    transaction_type = request.args.get("type", "all")
    search = request.args.get("q", "").strip()

    db = get_db()
    totals = db.execute(
        """
        SELECT
            COALESCE(SUM(CASE WHEN type = 'income' THEN amount END), 0) AS income,
            COALESCE(SUM(CASE WHEN type = 'expense' THEN amount END), 0) AS expense
        FROM transactions
        WHERE user_id = ? AND substr(transaction_date, 1, 7) = ?
        """,
        (g.user["id"], month),
    ).fetchone()

    category_totals = db.execute(
        """
        SELECT c.name, t.type, COALESCE(SUM(t.amount), 0) AS total
        FROM transactions t
        JOIN categories c ON c.id = t.category_id
        WHERE t.user_id = ? AND substr(t.transaction_date, 1, 7) = ?
        GROUP BY c.id, c.name, t.type
        ORDER BY total DESC
        LIMIT 8
        """,
        (g.user["id"], month),
    ).fetchall()

    sql = """
        SELECT t.*, c.name AS category_name
        FROM transactions t
        JOIN categories c ON c.id = t.category_id
        WHERE t.user_id = ? AND substr(t.transaction_date, 1, 7) = ?
    """
    params = [g.user["id"], month]
    if transaction_type in {"income", "expense"}:
        sql += " AND t.type = ?"
        params.append(transaction_type)
    if search:
        sql += " AND (t.description LIKE ? OR c.name LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    sql += " ORDER BY t.transaction_date DESC, t.id DESC"
    transactions = db.execute(sql, params).fetchall()

    income = float(totals["income"])
    expense = float(totals["expense"])
    return render_template(
        "dashboard.html",
        month=month,
        transaction_type=transaction_type,
        search=search,
        transactions=transactions,
        category_totals=category_totals,
        income=income,
        expense=expense,
        balance=income - expense,
    )


@app.route("/register", methods=("GET", "POST"))
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if not username:
            flash("Username is required.", "danger")
        elif len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
        elif password != confirmation:
            flash("Passwords do not match.", "danger")
        else:
            db = get_db()
            try:
                cursor = db.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username, generate_password_hash(password)),
                )
                db.commit()
            except sqlite3.IntegrityError:
                flash("That username is already taken.", "danger")
            else:
                create_default_categories(cursor.lastrowid)
                session.clear()
                session["user_id"] = cursor.lastrowid
                flash("Account created. Welcome to LedgerLite.", "success")
                return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid username or password.", "danger")
        else:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/transactions/new", methods=("GET", "POST"))
@login_required
def new_transaction():
    if request.method == "POST":
        return save_transaction()
    return render_template(
        "transaction_form.html",
        categories=user_categories(),
        transaction=None,
        today=date.today().isoformat(),
    )


@app.route("/transactions/<int:transaction_id>/edit", methods=("GET", "POST"))
@login_required
def edit_transaction(transaction_id):
    transaction = get_db().execute(
        "SELECT * FROM transactions WHERE id = ? AND user_id = ?",
        (transaction_id, g.user["id"]),
    ).fetchone()
    if transaction is None:
        flash("Transaction not found.", "danger")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        return save_transaction(transaction_id)

    return render_template(
        "transaction_form.html",
        categories=user_categories(),
        transaction=transaction,
        today=date.today().isoformat(),
    )


def save_transaction(transaction_id=None):
    amount = parse_amount(request.form.get("amount"))
    transaction_date = parse_transaction_date(request.form.get("transaction_date"))
    transaction_type = request.form.get("type")
    category_id = request.form.get("category_id")
    description = request.form.get("description", "").strip()

    category = get_db().execute(
        "SELECT * FROM categories WHERE id = ? AND user_id = ?",
        (category_id, g.user["id"]),
    ).fetchone()

    if transaction_type not in {"income", "expense"}:
        flash("Choose income or expense.", "danger")
    elif amount is None:
        flash("Enter a positive amount.", "danger")
    elif transaction_date is None:
        flash("Enter a valid date.", "danger")
    elif category is None or category["type"] != transaction_type:
        flash("Choose a matching category.", "danger")
    elif not description:
        flash("Description is required.", "danger")
    else:
        db = get_db()
        if transaction_id is None:
            db.execute(
                """
                INSERT INTO transactions
                    (user_id, category_id, type, amount, description, transaction_date)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (g.user["id"], category_id, transaction_type, amount, description, transaction_date),
            )
            flash("Transaction added.", "success")
        else:
            db.execute(
                """
                UPDATE transactions
                SET category_id = ?, type = ?, amount = ?, description = ?, transaction_date = ?
                WHERE id = ? AND user_id = ?
                """,
                (
                    category_id,
                    transaction_type,
                    amount,
                    description,
                    transaction_date,
                    transaction_id,
                    g.user["id"],
                ),
            )
            flash("Transaction updated.", "success")
        db.commit()
        return redirect(url_for("dashboard", month=transaction_date[:7]))

    transaction = request.form.to_dict()
    transaction["id"] = transaction_id
    return render_template(
        "transaction_form.html",
        categories=user_categories(),
        transaction=transaction,
        today=date.today().isoformat(),
    )


@app.route("/transactions/<int:transaction_id>/delete", methods=("POST",))
@login_required
def delete_transaction(transaction_id):
    db = get_db()
    db.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (transaction_id, g.user["id"]))
    db.commit()
    flash("Transaction deleted.", "success")
    return redirect(url_for("dashboard"))


@app.route("/categories", methods=("GET", "POST"))
@login_required
def categories():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_type = request.form.get("type")
        if not name:
            flash("Category name is required.", "danger")
        elif category_type not in {"income", "expense"}:
            flash("Choose income or expense.", "danger")
        else:
            try:
                get_db().execute(
                    "INSERT INTO categories (user_id, name, type) VALUES (?, ?, ?)",
                    (g.user["id"], name, category_type),
                )
                get_db().commit()
                flash("Category added.", "success")
            except sqlite3.IntegrityError:
                flash("You already have that category for this type.", "danger")
        return redirect(url_for("categories"))

    return render_template("categories.html", categories=user_categories())


if __name__ == "__main__":
    app.run(debug=True)
