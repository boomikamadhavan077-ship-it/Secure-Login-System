"""
Secure Login System - Flask Application
Thiranex Internship Mini Project
"""

import os
import re
import sqlite3
from functools import wraps
from datetime import timedelta

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    g,
)
from flask_wtf import FlaskForm, CSRFProtect
from flask_wtf.csrf import generate_csrf
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
import bcrypt

# ---------------------------------------------------------------------------
# Application Factory & Configuration
# ---------------------------------------------------------------------------

app = Flask(__name__)

# Secret key for session signing and CSRF tokens.
# In production, load this from an environment variable.
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "dev-secret-key-change-in-production-thiranex-2024"
)

# Session security settings
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=2)

# Database path (created automatically inside instance folder)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "instance", "users.db")

# Enable CSRF protection globally
csrf = CSRFProtect(app)


# ---------------------------------------------------------------------------
# Database Helpers
# ---------------------------------------------------------------------------

def get_db():
    """Return a connection to the SQLite database, creating it if needed."""
    if "db" not in g:
        os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        # Enable foreign keys and better concurrency
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    """Close the database connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the users table if it does not already exist."""
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()


# ---------------------------------------------------------------------------
# Password & Validation Utilities
# ---------------------------------------------------------------------------

def hash_password(plain_password: str) -> str:
    """Hash a password using bcrypt with a random salt."""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def check_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plain password against a stored bcrypt hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        password_hash.encode("utf-8"),
    )


def is_password_strong(password: str) -> tuple[bool, str]:
    """
    Validate password strength.
    Returns (is_valid, error_message).
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one digit."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character."
    return True, ""


# ---------------------------------------------------------------------------
# WTForms
# ---------------------------------------------------------------------------

class RegistrationForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Username is required."),
            Length(min=3, max=30, message="Username must be 3-30 characters."),
        ],
    )
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Email is required."),
            Email(message="Enter a valid email address."),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password is required."),
            Length(min=8, max=128),
        ],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(message="Please confirm your password."),
            EqualTo("password", message="Passwords must match."),
        ],
    )
    submit = SubmitField("Register")

    def validate_username(self, field):
        """Custom validator: username may contain only letters, numbers, underscore."""
        if not re.match(r"^[A-Za-z0-9_]+$", field.data):
            raise ValidationError(
                "Username may only contain letters, numbers and underscores."
            )

    def validate_password(self, field):
        """Enforce password strength rules."""
        is_valid, message = is_password_strong(field.data)
        if not is_valid:
            raise ValidationError(message)


class LoginForm(FlaskForm):
    identifier = StringField(
        "Username or Email",
        validators=[DataRequired(message="Username or email is required.")],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Password is required.")],
    )
    submit = SubmitField("Login")


# ---------------------------------------------------------------------------
# Authentication Decorators
# ---------------------------------------------------------------------------

def login_required(view):
    """Decorator that redirects unauthenticated users to the login page."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Redirect root URL based on authentication status."""
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    """User registration page."""
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    form = RegistrationForm()

    if form.validate_on_submit():
        username = form.username.data.strip()
        email = form.email.data.strip().lower()
        password = form.password.data

        db = get_db()

        # Check for existing username or email (parameterized query)
        existing = db.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (username, email),
        ).fetchone()

        if existing:
            flash("Username or email already registered. Please login instead.", "danger")
            return render_template("register.html", form=form)

        # Hash the password and insert the new user
        password_hash = hash_password(password)
        try:
            db.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, password_hash),
            )
            db.commit()
            flash("Registration successful! You can now log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            # Extra safety net for race conditions
            flash("Username or email already exists.", "danger")
            return render_template("register.html", form=form)

    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    """User login page."""
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    form = LoginForm()

    if form.validate_on_submit():
        identifier = form.identifier.data.strip()
        password = form.password.data

        db = get_db()

        # Allow login with either username or email
        user = db.execute(
            "SELECT id, username, email, password_hash FROM users "
            "WHERE username = ? OR email = ?",
            (identifier, identifier.lower()),
        ).fetchone()

        if user and check_password(password, user["password_hash"]):
            # Clear any previous session data and create a fresh session
            session.clear()
            session.permanent = True
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for("dashboard"))
        else:
            # Generic message to avoid user enumeration
            flash("Invalid username/email or password.", "danger")

    return render_template("login.html", form=form)


@app.route("/dashboard")
@login_required
def dashboard():
    """Protected dashboard – only accessible after login."""
    return render_template("dashboard.html", username=session.get("username"))


@app.route("/logout")
def logout():
    """Clear the session and redirect to login."""
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Context Processors & Error Handlers
# ---------------------------------------------------------------------------

@app.context_processor
def inject_csrf_token():
    """Make csrf_token available in all templates."""
    return dict(csrf_token=generate_csrf)


@app.errorhandler(404)
def not_found(error):
    flash("Page not found.", "warning")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Application Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Ensure database and tables exist before the first request
    with app.app_context():
        init_db()

    # debug=True is convenient for development.
    # Never enable debug mode in a production environment.
    app.run(host="127.0.0.1", port=5000, debug=True)
