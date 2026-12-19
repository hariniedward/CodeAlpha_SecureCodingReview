# Secure Coding Review: Findings Report

**Application:** Student Notes Portal (Python 3 and Flask)
**Reviewer:** Harini E | CodeAlpha Cyber Security Internship, Task 3
**Method:** Static analysis with Bandit 1.9.4, followed by manual code review
**Files reviewed:** `vulnerable_app.py` (before) and `secure_app.py` (after)

## 1. Summary

The application was reviewed for common web vulnerabilities. **Bandit reported 11 issues** in 7 categories (4 High, 4 Medium, 3 Low). **Manual review found 4 more categories** that Bandit cannot detect. After remediation, Bandit reports **0 issues**, and the 4 manual findings were fixed and re-checked by reading the code.

| Stage | High | Medium | Low | Total |
|---|---|---|---|---|
| Before (`vulnerable_app.py`) | 4 | 4 | 3 | 11 |
| After (`secure_app.py`) | 0 | 0 | 0 | 0 |

Bandit's own severity is shown in the table below. The "Risk" column is my assessment of real-world impact.

## 2. Findings

| ID | Vulnerability | Location | Found by | Risk | CWE | OWASP Top 10 (2021) |
|---|---|---|---|---|---|---|
| F-01 | SQL injection | lines 39, 49, 65 | Bandit B608 | Critical | CWE-89 | A03 Injection |
| F-02 | OS command injection | line 74 | Bandit B602 | Critical | CWE-78 | A03 Injection |
| F-03 | Flask debug mode enabled | line 94 | Bandit B201 | High | CWE-94 | A05 Security Misconfiguration |
| F-04 | Weak password hashing (MD5, unsalted) | lines 37, 47 | Bandit B324 | High | CWE-328, CWE-916 | A02 Cryptographic Failures |
| F-05 | Hardcoded secret key and admin password | lines 15, 17 | Bandit B105 | High | CWE-798 | A07 Identification and Authentication Failures |
| F-06 | Path traversal in file download | line 81 | Manual | High | CWE-22 | A01 Broken Access Control |
| F-07 | Reflected cross-site scripting (XSS) | line 58 | Manual | Medium | CWE-79 | A03 Injection |
| F-08 | Server bound to all network interfaces | line 94 | Bandit B104 | Medium | CWE-605 | A05 Security Misconfiguration |
| F-09 | Admin password sent in the URL | line 86 | Manual | Medium | CWE-598 | A07 Identification and Authentication Failures |
| F-10 | No input validation or password rules | lines 34, 35, 46 | Manual | Medium | CWE-20 | A04 Insecure Design |
| F-11 | `subprocess` module imported | line 10 | Bandit B404 | Low (informational) | CWE-78 | A03 Injection |

## 3. Details and remediation

### F-01 SQL injection (Critical)
**Problem:** User input is pasted into SQL text with f-strings, so an attacker can change the query. For example, the name `' OR '1'='1' --` skips the password check at login.
**Vulnerable code (line 49):**
```python
query = f"SELECT * FROM users WHERE name = '{name}' AND pw = '{pw}'"
```
**Fix:** Parameterized queries, so input is always treated as data.
```python
db.execute("SELECT pw FROM users WHERE name = ?", (name,))
```

### F-02 OS command injection (Critical)
**Problem:** `shell=True` with user input lets an attacker add commands, for example `host=google.com & whoami`.
**Vulnerable code (line 74):**
```python
subprocess.check_output("ping -n 1 " + host, shell=True)
```
**Fix:** Validate the host with an allow-list pattern, call the program with an argument list (no shell), use its full path and set a timeout.
```python
subprocess.run([ping_path, "-n", "1", host], capture_output=True, timeout=10)
```

### F-03 Debug mode enabled (High)
**Problem:** `debug=True` exposes the Werkzeug debugger, which can allow remote code execution.
**Fix:** `debug=False`. Use a production server for real deployments.

### F-04 Weak password hashing (High)
**Problem:** MD5 is fast and unsalted, so leaked hashes can be cracked quickly with rainbow tables.
**Fix:** `generate_password_hash()` and `check_password_hash()` from Werkzeug, which add a random salt and use a slow algorithm.

### F-05 Hardcoded secrets (High)
**Problem:** The secret key and admin password are in the source code, so anyone with the code (or the GitHub repo) has them. Bandit rates this Low, but the real impact is High.
**Fix:** Read secrets from environment variables, and store only a hash of the admin password.
```python
app.secret_key = os.environ["APP_SECRET_KEY"]
```

### F-06 Path traversal (High, manual finding)
**Problem:** `send_file("uploads/" + file)` accepts `../` sequences, so an attacker can read files outside the uploads folder.
**Fix:** `send_from_directory(UPLOAD_DIR, filename)`, which refuses paths that escape the folder.

### F-07 Reflected XSS (Medium, manual finding)
**Problem:** `/hello?name=<script>...</script>` is returned as raw HTML, so the script runs in the victim's browser.
**Fix:** Render with a template, where Jinja2 auto-escapes output.
```python
render_template_string("<h1>Hello {{ name }}</h1>", name=name)
```

### F-08 Bound to all interfaces (Medium)
**Problem:** `host="0.0.0.0"` makes the app reachable from the whole network.
**Fix:** `host="127.0.0.1"`, and put a reverse proxy in front when deploying.

### F-09 Admin password in the URL (Medium, manual finding)
**Problem:** Passwords in query strings end up in browser history, server logs and referrer headers.
**Fix:** Send it in a request header and compare against a hash.

### F-10 No input validation (Medium, manual finding)
**Problem:** Usernames, passwords and other inputs are accepted without any checks.
**Fix:** Allow-list patterns for usernames and hostnames, a minimum password length of 10, and length limits on search text.

### F-11 `subprocess` import (Low, informational)
**Note:** Bandit warns whenever this module is used. After the safe rewrite in F-02, the warning is documented with `# nosec` and a reason.

## 4. What Bandit missed

Bandit is a pattern-matching tool. It did **not** report F-06, F-07, F-09 or F-10, because those flaws depend on how data flows through the app and what the app is meant to do. This is why a good review uses a **static analyzer plus manual inspection**.

## 5. Secure coding checklist

- Never build SQL, shell commands or HTML by joining strings with user input.
- Keep secrets out of source code and out of Git.
- Hash passwords with a salted, slow algorithm.
- Validate all input with allow-lists, and escape all output.
- Turn debug mode off and bind to the narrowest interface.
- Re-run the scanner after every fix, and review manually as well.

## 6. Evidence

| File | Contents |
|---|---|
| `bandit_report_before.txt` | Bandit output for `vulnerable_app.py` (11 issues) |
| `bandit_report_after.txt` | Bandit output for `secure_app.py` (0 issues) |

*All code in `vulnerable_app.py` is intentionally insecure and was written only for this review.*
