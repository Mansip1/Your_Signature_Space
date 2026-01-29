import os
from flask import render_template
from werkzeug.security import check_password_hash
from flask import Flask, render_template, request, redirect
import sqlite3, os, uuid
from werkzeug.utils import secure_filename
from flask import session, url_for
from flask import Flask, render_template, request, redirect, flash
import smtplib
from email.message import EmailMessage

app = Flask(__name__)
app.secret_key = "supersecretkey123"   # you can change later
ADMIN_USERNAME = "YashwantSawner"
ADMIN_PASSWORD_HASH = "scrypt:32768:8:1$bxXC6Bct2ECns1SN$bafa81536087efded0a8247de6fab47eab659345b8c030c8e466f1b0e959228fc2c773d2f223f49e2c4c785b1397625b2d4a4f433b1ecf545d03225441b38665"
EMAIL_ADDRESS = "yoursignaturespace01@gmail.com"
EMAIL_PASSWORD = "Yashwant_Sawner@24"

UPLOAD_FOLDER = "static/uploads/renders"
LOGO_FOLDER = "static/uploads/logo"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(LOGO_FOLDER, exist_ok=True)

# ---------------- DATABASE ----------------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS renders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            section TEXT,
            category TEXT
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS logo (
            id INTEGER PRIMARY KEY,
            filename TEXT
        )
    """)
    db.commit()

init_db()

# ---------------- ROUTES ---------------

RENDER_BASE = "static/uploads/renders"

@app.route("/")
def home():
    # Only images directly inside renders/ (for slider)
    highlights = [
        f"uploads/renders/{img}"
        for img in os.listdir(RENDER_BASE)
        if img.lower().endswith((".jpg", ".png", ".jpeg"))
    ]
    return render_template("home.html", highlights=highlights)



@app.route("/portfolio")
def portfolio():
    base_path = os.path.join(app.static_folder, "uploads", "renders")

    categories = {}

    for category in os.listdir(base_path):
        category_path = os.path.join(base_path, category)

        if os.path.isdir(category_path):
            images = [
                img for img in os.listdir(category_path)
                if img.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
            ]

            categories[category] = images

    return render_template(
        "portfolio.html",
        categories=categories
    )




@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        subject = request.form.get("subject")
        message = request.form.get("message")

        send_email(name, email, subject, message)

        return redirect(url_for("contact"))

    return render_template("contact.html")




@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session["admin"] = True
            return redirect("/admin")
        else:
            error = "Invalid credentials"

    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/")

@app.route("/vr")
def vr():
    return render_template("vr.html")

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("admin"):
        return redirect("/login")

def send_email(name, email, subject, message):
    msg = EmailMessage()
    msg["From"] = "yoursignaturespace01@gmail.com"
    msg["To"] = "yoursignaturespace01@gmail.com"
    msg["Subject"] = f"New Enquiry: {subject}"

    msg.set_content(f"""
    Name: {name}
    Email: {email}

    Message:
    {message}
    """)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login("yoursignaturespace01@gmail.com", "qgqb quxd abbv xxec")
        server.send_message(msg)

    db = get_db()
    if request.method == "POST":
        # Logo upload
        if "logo" in request.files:
            logo_file = request.files["logo"]
            if logo_file.filename:
                name = "logo.png"
                logo_file.save(os.path.join(LOGO_FOLDER, name))
                db.execute("DELETE FROM logo")
                db.execute("INSERT INTO logo (id, filename) VALUES (1, ?)", (name,))
                db.commit()

        # Render upload
        files = request.files.getlist("renders")
        section = request.form.get("section")
        category = request.form.get("category")

        for file in files:
            if file.filename:
                ext = file.filename.split(".")[-1]
                filename = f"{uuid.uuid4()}.{ext}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                db.execute(
                    "INSERT INTO renders (filename, section, category) VALUES (?, ?, ?)",
                    (filename, section, category)
                )
        db.commit()
        return redirect("/admin")

    renders = db.execute("SELECT * FROM renders").fetchall()
    return render_template("admin_upload.html", renders=renders)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

