# Secure Login System

**Thiranex Internship Mini Project**

A professional, beginner-friendly secure authentication web application built with Python Flask and SQLite.

---

## Project Objective

Develop a secure login web application that implements:

- User registration with username, email and password
- Secure password hashing using **bcrypt**
- Login using username **or** email
- Password strength validation
- Prevention of duplicate usernames / emails
- SQL injection protection via parameterized queries
- Secure session management
- CSRF protection
- Protected dashboard
- Logout functionality
- Clean, responsive professional UI

---

## Technology Stack

| Layer        | Technology              |
|--------------|-------------------------|
| Frontend     | HTML5, CSS3             |
| Backend      | Python Flask 3          |
| Database     | SQLite                  |
| Password     | bcrypt                  |
| Forms / CSRF | Flask-WTF + WTForms     |
| Validation   | WTForms + custom rules  |

---

## Folder Structure

```
secure_login_system/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── instance/
│   └── users.db           # SQLite database (auto-created)
├── static/
│   └── style.css          # Stylesheet
└── templates/
    ├── base.html          # Base layout
    ├── register.html      # Registration page
    ├── login.html         # Login page
    └── dashboard.html     # Protected dashboard
```

---

## Setup & Execution (Windows PowerShell)

### 1. Open the project folder in VS Code

```powershell
cd path\to\secure_login_system
code .
```

### 2. Create a virtual environment

```powershell
python -m venv venv
```

### 3. Activate the virtual environment

```powershell
.\venv\Scripts\Activate.ps1
```

> If you get an execution policy error, run once:
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

### 5. Run the Flask application

```powershell
python app.py
```

### 6. Open in browser

```
http://127.0.0.1:5000
```

The application will automatically create the SQLite database and tables on first run.

---

## Features Implemented

- ✅ User registration (username, email, password)
- ✅ bcrypt password hashing (cost factor 12)
- ✅ Login with username **or** email
- ✅ Strong password validation (length, upper, lower, digit, special char)
- ✅ Duplicate username / email prevention
- ✅ Parameterized SQL queries (SQL injection safe)
- ✅ Flask sessions with HttpOnly + SameSite cookies
- ✅ CSRF protection on all forms (Flask-WTF)
- ✅ Login-required decorator for protected routes
- ✅ Flash messages for success / error feedback
- ✅ Fully responsive professional UI
- ✅ Automatic database creation

---

## How to Test

| Test Case                        | Steps                                                                 | Expected Result                                      |
|----------------------------------|-----------------------------------------------------------------------|------------------------------------------------------|
| New user registration            | Fill valid data → Register                                            | Success message → redirected to login                |
| Duplicate registration           | Register same username/email again                                    | Error: already registered                            |
| Successful login                 | Enter correct credentials                                             | Redirected to dashboard                              |
| Incorrect password               | Enter wrong password                                                  | "Invalid username/email or password"                 |
| Weak password                    | Password without uppercase / digit / special char                     | Validation error shown under password field          |
| SQL injection attempt            | Try `' OR '1'='1` in login fields                                     | Login fails safely (parameterized query)             |
| Dashboard without login          | Visit `/dashboard` while logged out                                   | Redirected to login with warning                     |
| Logout                           | Click Logout                                                          | Session cleared → back to login                      |
| Session after logout             | Try to access dashboard again                                         | Access denied                                        |

---

## Security Explanation

### 1. bcrypt Password Hashing
- Passwords are never stored in plain text.
- bcrypt automatically generates a unique salt per password.
- Cost factor of 12 makes brute-force attacks computationally expensive.
- Verification uses constant-time comparison.

### 2. Parameterized SQL Queries
- All database operations use `?` placeholders.
- User input is never concatenated into SQL strings.
- This completely prevents classic SQL injection attacks.

### 3. CSRF Protection
- Flask-WTF generates a unique CSRF token for every form.
- Tokens are validated on every POST request.
- Prevents attackers from submitting forged requests on behalf of a logged-in user.

### 4. Session Management
- After successful login a new session is created.
- Session cookie is marked `HttpOnly` (not accessible via JavaScript).
- `SameSite=Lax` reduces risk of cross-site request attacks.
- Session lifetime is limited (2 hours).
- Logout explicitly clears the entire session.

### 5. Secure Cookies & Input Validation
- Server-side validation of username format, email, and password strength.
- Generic error messages on login failure prevent user enumeration.
- No sensitive data is exposed in error messages or logs.

---

## Project Explanation (for Internship Evaluation)

This project demonstrates a complete understanding of modern web authentication fundamentals:

1. **Separation of concerns** – Python logic, HTML templates and CSS are cleanly separated.
2. **Security-first design** – Password hashing, CSRF, parameterized queries and secure sessions are implemented from the start.
3. **User experience** – Clear validation messages, flash notifications and a responsive UI.
4. **Professional structure** – Meaningful names, comments where needed, and production-ready configuration patterns.
5. **Real-world practices** – Automatic database initialization, environment-based secret key support, and proper session handling.

The optional 2FA feature was not implemented to keep the project focused and maintainable within the mini-project scope. The architecture, however, can be extended easily with TOTP-based 2FA if required.

---

## 10 Technical Viva / Interview Questions & Answers

**1. Why do we use bcrypt instead of plain SHA-256 for passwords?**  
bcrypt is intentionally slow and includes a salt. SHA-256 is fast, making brute-force feasible. bcrypt’s adaptive cost factor protects against future hardware improvements.

**2. What is a salt and why is it important?**  
A salt is random data added to a password before hashing. It ensures identical passwords produce different hashes and defeats rainbow-table attacks.

**3. How do parameterized queries prevent SQL injection?**  
The database engine treats user input as data, not as executable SQL. Even if an attacker inputs `' OR 1=1 --`, it is never interpreted as part of the query structure.

**4. What does the `@login_required` decorator do?**  
It checks whether a valid `user_id` exists in the session. If not, the user is redirected to the login page before the protected view is executed.

**5. Explain CSRF and how this project protects against it.**  
CSRF (Cross-Site Request Forgery) tricks a logged-in user’s browser into submitting a request. Flask-WTF embeds a unique token in every form that the server validates on POST.

**6. Why is the session cookie marked HttpOnly?**  
HttpOnly prevents client-side JavaScript from reading the cookie, mitigating the impact of XSS attacks that try to steal session tokens.

**7. What happens if two users try to register the same username at the exact same time?**  
The database UNIQUE constraint raises an IntegrityError. The application catches it and shows a friendly error message.

**8. Why do we clear the session before setting new values on login?**  
To prevent session fixation attacks. An attacker could pre-set a session ID; clearing ensures a fresh, server-controlled session is issued.

**9. What is the difference between authentication and authorization in this project?**  
Authentication = verifying identity (login). Authorization = deciding what a verified user can access (the `@login_required` decorator protects the dashboard).

**10. How would you deploy this application securely in production?**  
- Set a strong `SECRET_KEY` from environment variables  
- Disable Flask debug mode  
- Use HTTPS  
- Prefer a production WSGI server (Gunicorn / Waitress)  
- Consider a more robust database (PostgreSQL) and add rate limiting

---

## Limitations (Honest Assessment)

- SQLite is suitable for learning and small deployments; concurrent write performance is limited.
- No email verification or password-reset flow (out of mini-project scope).
- No rate limiting / account lockout after failed attempts.
- 2FA is not implemented (can be added later with `pyotp`).
- Secret key is hardcoded for development convenience; must be changed for any real deployment.

---

## Author

Developed as a Thiranex internship mini project.  
Built with Python, Flask, SQLite and modern security best practices.
