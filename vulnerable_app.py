"""
Student Notes Portal (VULNERABLE VERSION)
Author: Harini E | CodeAlpha Cyber Security Internship, Task 3

WARNING: This app is intentionally insecure. It exists only to be reviewed.
Never deploy it. Never reuse any of its patterns in real projects.
"""
import hashlib
import sqlite3
import subprocess

from flask import Flask, request, send_file

app = Flask(__name__)
app.secret_key = "supersecret123"          # hardcoded secret

ADMIN_PASSWORD = "admin@123"               # hardcoded credential
DB = "notes.db"


def get_db():
    return sqlite3.connect(DB)


def setup():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS users (name TEXT, pw TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS notes (owner TEXT, body TEXT)")
    db.commit()


@app.route("/register", methods=["POST"])
def register():
    name = request.form["name"]
    pw = request.form["password"]
    # weak, unsalted hash, no password rules
    hashed = hashlib.md5(pw.encode()).hexdigest()
    db = get_db()
    db.execute(f"INSERT INTO users VALUES ('{name}', '{hashed}')")
    db.commit()
    return "Registered"


@app.route("/login", methods=["POST"])
def login():
    name = request.form["name"]
    pw = hashlib.md5(request.form["password"].encode()).hexdigest()
    # SQL injection: user input pasted straight into the query
    query = f"SELECT * FROM users WHERE name = '{name}' AND pw = '{pw}'"
    row = get_db().execute(query).fetchone()
    return "Welcome " + name if row else "Wrong login"


@app.route("/hello")
def hello():
    name = request.args.get("name", "guest")
    # reflected XSS: user input returned as raw HTML
    return f"<h1>Hello {name}</h1>"


@app.route("/search")
def search():
    term = request.args.get("q", "")
    rows = get_db().execute(
        "SELECT body FROM notes WHERE body LIKE '%" + term + "%'"
    ).fetchall()
    return "<br>".join(r[0] for r in rows)


@app.route("/ping")
def ping():
    host = request.args.get("host", "localhost")
    # command injection: shell=True with user input
    out = subprocess.check_output("ping -n 1 " + host, shell=True)
    return out


@app.route("/download")
def download():
    # path traversal: ../ can escape the uploads folder
    return send_file("uploads/" + request.args.get("file", ""))


@app.route("/admin")
def admin():
    if request.args.get("password") == ADMIN_PASSWORD:
        return "Admin panel"
    return "Denied"


if __name__ == "__main__":
    setup()
    # debug mode and open to the whole network
    app.run(host="0.0.0.0", port=5000, debug=True)
