"""
Student Notes Portal (SECURE VERSION)
Author: Harini E | CodeAlpha Cyber Security Internship, Task 3

Every issue found in vulnerable_app.py is fixed here.
See FINDINGS.md for the full list of findings and fixes.
"""
import os
import re
import shutil
import sqlite3
import subprocess  # nosec B404

from flask import Flask, abort, render_template_string, request, send_from_directory
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
# Secrets come from environment variables, never from source code
app.secret_key = os.environ["APP_SECRET_KEY"]
ADMIN_HASH = os.environ["ADMIN_PASSWORD_HASH"]

DB = "notes.db"
UPLOAD_DIR = os.path.abspath("uploads")
NAME_RE = re.compile(r"^[A-Za-z0-9_]{3,30}$")
HOST_RE = re.compile(r"^[A-Za-z0-9.-]{1,253}$")


def get_db():
    return sqlite3.connect(DB)


def setup():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS users (name TEXT UNIQUE, pw TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS notes (owner TEXT, body TEXT)")
    db.commit()


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "")
    pw = request.form.get("password", "")
    if not NAME_RE.match(name) or len(pw) < 10:
        abort(400, "Invalid name or password too short (minimum 10 characters)")
    # salted, slow hash instead of plain MD5
    hashed = generate_password_hash(pw)
    db = get_db()
    # parameterized query
    db.execute("INSERT INTO users VALUES (?, ?)", (name, hashed))
    db.commit()
    return "Registered"


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("name", "")
    pw = request.form.get("password", "")
    row = get_db().execute(
        "SELECT pw FROM users WHERE name = ?", (name,)
    ).fetchone()
    if row and check_password_hash(row[0], pw):
        return render_template_string("Welcome {{ n }}", n=name)
    return "Wrong login", 401


@app.route("/hello")
def hello():
    name = request.args.get("name", "guest")
    # Jinja2 auto-escapes {{ name }}, which stops XSS
    return render_template_string("<h1>Hello {{ name }}</h1>", name=name)


@app.route("/search")
def search():
    term = request.args.get("q", "")[:100]
    rows = get_db().execute(
        "SELECT body FROM notes WHERE body LIKE ?", (f"%{term}%",)
    ).fetchall()
    return render_template_string(
        "{% for r in rows %}{{ r[0] }}<br>{% endfor %}", rows=rows
    )


@app.route("/ping")
def ping():
    host = request.args.get("host", "localhost")
    if not HOST_RE.match(host):
        abort(400, "Invalid host")
    ping_path = shutil.which("ping")  # full path, not a bare name
    if not ping_path:
        abort(500, "ping not available")
    # argument list, no shell, validated input, with a timeout
    result = subprocess.run(  # nosec B603
        [ping_path, "-n", "1", host],
        capture_output=True, text=True, timeout=10, check=False,
    )
    return render_template_string("<pre>{{ out }}</pre>", out=result.stdout)


@app.route("/download")
def download():
    # send_from_directory blocks ../ path traversal
    return send_from_directory(UPLOAD_DIR, request.args.get("file", ""))


@app.route("/admin")
def admin():
    if check_password_hash(ADMIN_HASH, request.headers.get("X-Admin-Password", "")):
        return "Admin panel"
    return "Denied", 403


if __name__ == "__main__":
    setup()
    # debug off, local only
    app.run(host="127.0.0.1", port=5000, debug=False)
