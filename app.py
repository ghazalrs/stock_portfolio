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
    """Show portfolio of stocks"""
    symbol = db.execute("SELECT symbol FROM purchases WHERE username = ?", session.get["username"])
    shares = db.execute("SELECT SUM(shares) FROM purchases WHERE username = ? GROUP BY symbol", session.get["username"])
    price = lookup(symbol)
    total = shares * price
    cash = db.execute("SELECT balance FROM purchases WHERE username = ?", session.get["username"])
    balance = total + cash
    render_template("portfolio.html", symbol=symbol, shares=shares, price=price, total=total, cash=cash, balance=balance)

@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "GET":
        return render_template("buy.html")
    else:
        symbol = request.form.get("symbol")
        if not symbol:
            return apology("Symbol required!")
        elif lookup(symbol) = None:
            return apology("Invalid symbol!")
        result[] = lookup(symbol)
        cash = db.execute("SELECT cash FROM users WHERE username = ?", session.get["username"])
        if cash < result["price"]:
            return apology("Your balance is not enough for this purchase!")
        else:
            shares = request.form.get("shares")
            if shares <= 0:
                return apology("Please enter a valid number of shares!")
            total = usd(shares * result["price"])
            render_template("bought.html", symbol=result["symbol"], shares=shares, price=result["price"], total=total)
            balance = cash - (shares * result["price"])
            db.execute("CREATE TABLE purchases (username TEXT NOT NULL, symbol TEXT NOT NULL, price NUMERIC NOT NULL, balance NUMERIC NOT NULL")
            db.execute("INSERT INTO purchases (username, symbol, price, balance) VALUES (?, ?, ?, ?)", username, symbol, total, balance)
            db.execute("UPDATE users SET cash = (SELECT balance FROM purchases) WHERE username = ?", username)
    redirect("/")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""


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
        session["username"] = request.form["username"]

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
    if request.method == "GET":
        return render_template("quote.html")
    else:
        symbol = request.form.get("symbol")
        if not symbol:
            return apology("symbol required!")
        result[] = lookup(symbol)
        if result["price"] = None:
            return apology("Invalid symbol!")
        return render_template("quoted.html", symbol=result["symbol"], price=usd(result["price"]))


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "GET":
        return render_template("register.html")

    else:
        username = request.form.get("username")
        if not username:
            return apology("Username required!")
        try:
            db.execute("INSERT INTO users (username) VALUES (?)", username)
        except ValueError:
            return apology("Username is taken!")

        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        if not password or not confirmation:
            return apology("Password required!")
        try:
            db.execute("INSERT INTO users (password) VALUES (?)", generate_password_hash(password))
        except ValueError:
            return apology("Password is taken!")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    if request.method == "GET":
        symbols = db.execute("SELECT symbol FROM purchases WHERE username = ?", session.get["username"])
        return render_template("sell.html", symbols=symbols)
    else:
        symbol = request.form.get("symbol")
        shares_form = request.form.get("shares")
        shares_sql = db.execute("SELECT shares FROM purchases WHERE symbol = ?", symbol)
        if shares_form > shares_sql or shares_form < 1:
            return apology("Please enter a valid number of shares!")
        price = lookup(symbol)
        cash = db.execute("SELECT cash FROM users WHERE username = ?", session.get["username"])
        balance = cash + (price * shares_form)
        db.execute("CREATE TABLE sell (username TEXT NOT NULL, symbol TEXT NOT NULL, price NUMERIC NOT NULL, balance NUMERIC NOT NULL")
        db.execute("INSERT INTO sell (username, symbol, price, balance) VALUES (?, ?, ?, ?)", session.get["username"], symbol, price, balance)
        db.execute("UPDATE users SET cash = (SELECT balance FROM purchases) WHERE username = ?", username)
    redirect("/")

