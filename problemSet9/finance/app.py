import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    user = db.execute('SELECT * FROM users WHERE id = ?', session['user_id'])[0]
    portfolio = db.execute('SELECT * FROM portfolio WHERE user_id =?', user['id'])
    grand_total = user['cash']
    for stock in portfolio:
        quote = lookup(stock["symbol"])
        stock["price"] = quote["price"]
        stock["name"] = quote["name"]
        stock["total_value"] = quote["price"] * stock["shares"]
        grand_total += stock["total_value"]

    context = {
        'portfolio': portfolio,
        'user_cash': user['cash'],
        'grand_total': grand_total,
    }
    return render_template('index.html', context=context)


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    if request.method == 'POST':
        symbol = request.form.get('symbol')
        try:
            shares = int(request.form.get('shares'))
        except ValueError:
            return apology('Shares must be a valid postive number')
        if not symbol or not shares:
            return apology('Missing details!')
        if shares < 1:
            return apology('Invalid Shares!')
        stock = lookup(symbol)
        if not stock:
            return apology('Stock symbol doesnt exist!')

        user = db.execute('SELECT * FROM users WHERE id = ?', session['user_id'])[0]
        if user['cash'] < stock['price']*shares:
            return apology("Insufficient funds!")

        cash_left = user['cash'] - (stock['price']*shares)

        already_owned = db.execute(
            'SELECT * FROM portfolio WHERE user_id = ? AND symbol = ?', user['id'], stock['symbol'])
        if already_owned:
            initial_shares = already_owned[0].get('shares')
            final_shares = initial_shares + shares
            db.execute("UPDATE portfolio SET shares = ? WHERE user_id = ? and symbol = ?",
                       final_shares, user['id'], stock['symbol'])
        else:
            db.execute('INSERT INTO portfolio(user_id,symbol,shares) VALUES(?,?,?);',
                       user['id'], stock['symbol'], shares)
        db.execute('UPDATE users SET cash = ? WHERE id = ?', cash_left, user['id'])
        db.execute('''INSERT INTO transactions(user_id,symbol,shares,price,type)
                   VALUES(?,?,?,?,?)''', user['id'], stock['symbol'], shares, stock['price'], 'BUY')
        return redirect('/')

    else:
        return render_template('buy.html')


@app.route("/history")
@login_required
def history():
    user = db.execute('SELECT * FROM users WHERE id = ?', session['user_id'])[0]
    transactions = db.execute(
        "SELECT user_id,symbol,shares,price,type,DATE(timestamp) AS date,TIME(timestamp) AS time FROM transactions WHERE user_id = ? ORDER BY timestamp DESC", user['id'])
    return render_template('history.html', transactions=transactions)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""
    if request.method == 'POST':
        symbol = request.form.get('symbol')
        stock = lookup(symbol)
        if stock:
            # stock['price'] = usd(stock['price'])
            return render_template('quoted.html', stock=stock)
        else:
            return apology('Symbol does not exist!')
    else:
        return render_template('quote.html')


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirmation = request.form.get('confirmation')

        # Checking for missing credentials
        if not username or not password or not confirmation:
            return apology('Missing Credentials!')

        # checking if password matches confirm password field
        if password != confirmation:
            return apology('confirm password should be same as password!')

        hashed_password = generate_password_hash(password)
        try:
            db.execute('INSERT INTO users(username, hash) VALUES(?,?)', username, hashed_password)
            return redirect('/login')
        except ValueError:
            return apology('Username already exists!')

    else:
        return render_template('register.html')


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    user = db.execute('SELECT * FROM users WHERE id = ?', session['user_id'])[0]
    user_portfolio = db.execute('SELECT symbol FROM portfolio WHERE user_id = ?', user['id'])
    stocks = [stock['symbol'] for stock in user_portfolio]
    if request.method == 'POST':
        stock_sold = request.form.get('symbol')
        shares_sold = int(request.form.get('shares'))
        if not stock_sold or not shares_sold or shares_sold < 1 or not (stock_sold in stocks):
            return apology('Select a Valid Stock!')
        shares_owned = db.execute(
            'SELECT shares FROM portfolio WHERE user_id = ? AND symbol = ?', user['id'], stock_sold)[0]['shares']
        if shares_sold > shares_owned:
            return apology('Not Enough Shares!')

        stock_price = lookup(stock_sold)['price']
        current_total_value = stock_price*shares_sold
        shares_left = shares_owned - shares_sold

        if shares_left == 0:
            db.execute('DELETE FROM portfolio WHERE user_id = ? AND symbol = ?',
                       user['id'], stock_sold)
        else:
            db.execute('UPDATE portfolio SET shares = ? WHERE user_id = ? AND symbol = ?',
                       shares_left, user['id'], stock_sold)

        db.execute('UPDATE users SET cash = cash+? WHERE id = ?', current_total_value, user['id'])
        db.execute('INSERT INTO transactions(user_id,symbol,shares,price,type) VAlUES(?,?,?,?,?)',
                   user['id'], stock_sold, shares_sold, stock_price, 'SELL')

        return redirect('/')
    else:

        return render_template('sell.html', stocks=stocks)


@app.route('/change-pass', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        user = db.execute('SELECT * FROM users WHERE id = ?', session['user_id'])[0]
        current_pass = request.form.get('current_pass')
        new_pass = request.form.get('new_pass')

        if not current_pass or not new_pass:
            return apology('Fill all fields!')

        if not check_password_hash(user['hash'], current_pass):
            return apology('Wrong current password!')

        if current_pass == new_pass:
            return apology('New Password cannot be same as current password!')

        hash = generate_password_hash(new_pass)
        db.execute('UPDATE users SET hash = ? WHERE id = ?;', hash, user['id'])

        return redirect('/login')
    else:
        return render_template('change_pass.html')
