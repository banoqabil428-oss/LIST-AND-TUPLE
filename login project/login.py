
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

import sqlite3

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


app = Flask(__name__)

app.secret_key = "my_login_project_secret_key_2026"


# =================================
# DATABASE CONNECTION
# =================================

def get_db():

    conn = sqlite3.connect("users.db")

    conn.row_factory = sqlite3.Row

    return conn


# =================================
# CREATE DATABASE TABLE
# =================================

def create_table():

    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            email TEXT UNIQUE NOT NULL,

            password TEXT NOT NULL

        )
    """)

    conn.commit()

    conn.close()

    print("Database connected successfully!")


# =================================
# LOGIN PAGE
# =================================

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()

        password = request.form.get("password", "")

        print("\n========== LOGIN DEBUG ==========")

        print("Email entered:", email)

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        conn.close()

        if user:

            print("USER FOUND")

            if check_password_hash(user["password"], password):

                print("PASSWORD CORRECT")
                print("LOGIN SUCCESSFUL")

                session.clear()

                session["user_id"] = user["id"]

                session["user"] = user["name"]

                flash("Login successful!", "success")

                return redirect(url_for("dashboard"))

            else:

                print("PASSWORD INCORRECT")

        else:

            print("USER NOT FOUND")

        print("================================\n")

        flash("Invalid email or password!", "error")

    return render_template("login.html")


# =================================
# REGISTRATION PAGE
# =================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        email = request.form.get("email", "").strip().lower()

        password = request.form.get("password", "")

        print("\n========== REGISTER DEBUG ==========")

        if not name or not email or not password:

            flash("All fields are required!", "error")

            return redirect(url_for("register"))

        if len(password) < 8:

            flash(
                "Password must contain at least 8 characters!",
                "error"
            )

            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        conn = get_db()

        try:

            conn.execute(
                """
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
                """,

                (name, email, hashed_password)

            )

            conn.commit()

            print("NEW USER REGISTERED:", email)

            flash(
                "Account created successfully! Please login.",
                "success"
            )

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:

            print("EMAIL ALREADY EXISTS")

            flash("This email is already registered!", "error")

        finally:

            conn.close()

        print("====================================\n")

    return render_template("register.html")


# =================================
# DASHBOARD PAGE
# =================================

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:

        print("UNAUTHORIZED DASHBOARD ACCESS")

        flash("Please login first!", "error")

        return redirect(url_for("login"))

    print("DASHBOARD OPENED")

    return render_template(
        "dashboard.html",
        username=session["user"]
    )


# =================================
# LOGOUT
# =================================

@app.route("/logout")
def logout():

    session.clear()

    print("USER LOGGED OUT")

    flash("You have logged out successfully!", "success")

    return redirect(url_for("login"))


# =================================
# RUN APPLICATION
# =================================

if __name__ == "__main__":

    create_table()

    print("\n================================")
    print("LOGIN SYSTEM STARTED")
    print("================================")

    app.run(debug=True)
