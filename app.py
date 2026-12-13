from flask import Flask, render_template, redirect, url_for, flash
import sqlite3
import requests
from datetime import datetime

app = Flask(__name__)
app.secret_key = "quote-generator-secret"
DB_NAME = "quotes.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS quotes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quote TEXT UNIQUE,
                author TEXT,
                fetched_at TEXT
            )
        """)

@app.route("/")
def home():
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        history = conn.execute(
            "SELECT * FROM quotes ORDER BY id DESC LIMIT 10"
        ).fetchall()
    return render_template("index.html", history=history)

@app.route("/new")
def new_quote():
    try:
        response = requests.get(
            "https://dummyjson.com/quotes/random",
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("""
                INSERT OR IGNORE INTO quotes
                (quote, author, fetched_at)
                VALUES (?, ?, ?)
            """, (
                data["quote"],
                data["author"],
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

    except requests.RequestException:
        flash("Unable to connect to Quotes API. Please try again.")
    except (KeyError, ValueError):
        flash("Invalid quote response. Please try again.")

    return redirect(url_for("home"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
