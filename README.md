# Secure Login System

A secure web-based authentication application developed using Python Flask and SQLite as part of the Thiranex Internship.

## Features

- User registration and login
- Secure password hashing using bcrypt
- SQLite database integration
- Input validation
- SQL injection protection using parameterized queries
- Session management
- Protected user dashboard
- Logout functionality
- CSRF protection
- Responsive user interface

## Technologies Used

- Python
- Flask
- SQLite
- HTML5
- CSS3
- bcrypt
- Flask-WTF

## Installation

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install the dependencies:

   `pip install -r requirements.txt`

4. Run the application:

   `python app.py`

5. Open `http://127.0.0.1:5000` in your browser.

## Project Structure

- `app.py` – Flask backend and authentication logic
- `templates/` – HTML pages
- `static/` – CSS styling
- `requirements.txt` – Project dependencies

## Security

Passwords are stored as bcrypt hashes rather than plain text. Parameterized SQL queries help prevent SQL injection. CSRF protection and session management provide additional security.

## Internship Project

Developed as a Secure Login System mini project for the Thiranex Internship.