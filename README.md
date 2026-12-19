<p align="center"><img src="banner.svg" alt="Secure Coding Review banner" width="100%"></p>

<p align="center">
  <img src="https://img.shields.io/badge/CodeAlpha-Task%203-f0a830?style=for-the-badge&labelColor=12171d" alt="Task 3">
  <img src="https://img.shields.io/badge/Before-11%20issues-b3261e?style=for-the-badge" alt="Before: 11 issues">
  <img src="https://img.shields.io/badge/After-0%20issues-2e7d4f?style=for-the-badge" alt="After: 0 issues">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/Bandit-1.9.4-12171d?style=for-the-badge" alt="Bandit">
</p>

<p align="center"><b>A hands-on security audit of a Flask web app: find the flaws, fix them, and prove the fix with a scanner.</b></p>

---

## Contents

[Overview](#overview) | [Results](#results-at-a-glance) | [Workflow](#how-the-review-was-done) | [Findings](#findings-summary) | [Files](#project-structure) | [Run the scan](#run-the-scan-yourself) | [Task mapping](#how-this-meets-the-codealpha-task) | [Skills](#skills-demonstrated)

## Overview

This project is my submission for **CodeAlpha Cyber Security Internship, Task 3: Secure Coding Review**.

| | |
|---|---|
| **Application audited** | Student Notes Portal (Python 3 and Flask) |
| **Language** | Python |
| **Tools** | Bandit (static analysis) and manual code review |
| **Standards used** | OWASP Top 10 (2021) and MITRE CWE |
| **Deliverables** | Vulnerable code, secure code, findings report, scan evidence |

The vulnerable app was written on purpose with realistic mistakes, so every finding can be demonstrated, explained and fixed safely.

## Results at a glance

| Stage | High | Medium | Low | Total |
|---|:---:|:---:|:---:|:---:|
| Before: `vulnerable_app.py` | 4 | 4 | 3 | **11** |
| After: `secure_app.py` | 0 | 0 | 0 | **0** |

- **11 issues** in 7 categories were reported by Bandit.
- **4 more flaws** were found only through manual review, because a scanner cannot see them.
- **All findings** were fixed and documented with a CWE and OWASP reference.

## How the review was done

```mermaid
flowchart LR
  A[Write the vulnerable app] --> B[Scan with Bandit]
  B --> C[Manual code review]
  C --> D[Document findings]
  D --> E[Fix the code]
  E --> F[Re-scan: 0 issues]
```

1. **Scan:** Bandit analysed the source and flagged risky patterns.
2. **Review:** I read every route by hand to catch logic flaws that tools miss.
3. **Document:** Each finding got a severity, location, CWE, OWASP category, impact and remediation.
4. **Fix:** The secure version replaces each unsafe pattern with a safe one.
5. **Verify:** Bandit was run again and reported no issues.

## Findings summary

| ID | Vulnerability | Risk | Found by | CWE | Fix |
|---|---|:---:|:---:|---|---|
| F-01 | SQL injection | Critical | Bandit | CWE-89 | Parameterized queries |
| F-02 | OS command injection | Critical | Bandit | CWE-78 | Input allow-list, no shell, timeout |
| F-03 | Flask debug mode on | High | Bandit | CWE-94 | `debug=False` |
| F-04 | Weak MD5 password hashing | High | Bandit | CWE-328 | Salted hash (Werkzeug) |
| F-05 | Hardcoded secrets | High | Bandit | CWE-798 | Environment variables |
| F-06 | Path traversal | High | Manual | CWE-22 | `send_from_directory` |
| F-07 | Reflected XSS | Medium | Manual | CWE-79 | Auto-escaped templates |
| F-08 | Bound to all interfaces | Medium | Bandit | CWE-605 | Bind to `127.0.0.1` |
| F-09 | Admin password in the URL | Medium | Manual | CWE-598 | Send in a request header |
| F-10 | No input validation | Medium | Manual | CWE-20 | Allow-list patterns and limits |
| F-11 | `subprocess` import | Low | Bandit | CWE-78 | Documented after safe rewrite |

Full details, vulnerable code, fixes and explanations are in **[FINDINGS.md](FINDINGS.md)**.

## Project structure

```
CodeAlpha_SecureCodingReview/
├── vulnerable_app.py          Intentionally insecure app (never deploy)
├── secure_app.py              Remediated version
├── FINDINGS.md                Full findings and remediation report
├── bandit_report_before.txt   Scan evidence: 11 issues
├── bandit_report_after.txt    Scan evidence: 0 issues
├── banner.svg                 README banner
└── README.md                  This file
```

## Run the scan yourself

```
pip install bandit
python -m bandit vulnerable_app.py
python -m bandit secure_app.py
```

Only scan the files. Do not run `vulnerable_app.py` on a real network.

To run the secure version, set its secrets first:

```
set APP_SECRET_KEY=choose-a-long-random-value
set ADMIN_PASSWORD_HASH=<hash from werkzeug.security.generate_password_hash>
python secure_app.py
```

## How this meets the CodeAlpha task

| Task requirement | Where it is covered |
|---|---|
| Select a language and application to audit | Python and a Flask web app |
| Perform a code review for vulnerabilities | Bandit scan plus manual review |
| Use static analyzers or manual inspection | Both were used |
| Provide recommendations and best practices | `FINDINGS.md`, sections 3 and 5 |
| Document findings and suggest remediation | `FINDINGS.md` and `secure_app.py` |

## Skills demonstrated

Static application security testing (SAST), manual code review, OWASP Top 10 and CWE mapping, secure coding in Python, vulnerability reporting and remediation verification.

## Disclaimer

Made for education only. The vulnerable code is deliberate and must never be used in real projects.

---

<p align="center">Built by <b>Harini E</b> | CodeAlpha Cyber Security Intern | <a href="https://github.com/hariniedward">GitHub: hariniedward</a></p>
