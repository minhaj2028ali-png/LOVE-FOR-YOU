import os
import uuid
from pathlib import Path
from functools import wraps
from flask import Flask, request, jsonify, session, redirect, url_for, render_template_string, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("APP_SECRET", "change-this-secret-before-public-hosting")
app.config["MAX_CONTENT_LENGTH"] = 170 * 1024 * 1024

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
ALLOWED = {"jpg", "jpeg", "png", "gif", "webp"}

def logged_in(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return send_from_directory(".", "index.html")

@app.route("/style.css")
def style_file():
    return send_from_directory(".", "style.css")

@app.route("/script.js")
def script_file():
    return send_from_directory(".", "script.js")

@app.route("/api/upload", methods=["POST"])
def upload():
    files = request.files.getlist("photos")
    if not files or not any(f.filename for f in files):
        return jsonify(error="কোনো ছবি নির্বাচন করা হয়নি"), 400

    if len([f for f in files if f.filename]) > 20:
        return jsonify(error="একবারে সর্বোচ্চ ২০টি ছবি পাঠানো যাবে"), 400

    saved = []
    for file in files:
        if not file.filename:
            continue
        name = secure_filename(file.filename)
        ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if ext not in ALLOWED or not (file.mimetype or "").startswith("image/"):
            continue
        file.stream.seek(0, 2)
        size = file.stream.tell()
        file.stream.seek(0)
        if size > 8 * 1024 * 1024:
            continue
        new_name = uuid.uuid4().hex + "." + ext
        file.save(UPLOAD_DIR / new_name)
        saved.append(new_name)

    if not saved:
        return jsonify(error="গ্রহণযোগ্য ছবি পাওয়া যায়নি"), 400

    return jsonify(message="ছবি সফলভাবে পাঠানো হয়েছে ❤️", count=len(saved))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if ADMIN_PASSWORD and request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("dashboard"))
        return "ভুল পাসওয়ার্ড অথবা ADMIN_PASSWORD সেট করা হয়নি।", 401

    return """
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>LOVE FOR YOU - Login</title>
    <body style="background:#ffe0ec;font-family:sans-serif;text-align:center;padding:40px">
    <h2>🌹 Owner Dashboard</h2>
    <form method="post">
    <input name="password" type="password" placeholder="Dashboard Password" required>
    <button type="submit">Login ❤️</button>
    </form></body>
    """

@app.route("/admin")
@logged_in
def dashboard():
    photos = sorted(
        [p.name for p in UPLOAD_DIR.iterdir() if p.is_file()],
        reverse=True
    )
    return render_template_string("""
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>LOVE FOR YOU Dashboard</title>
    <body style="background:#ffe0ec;font-family:sans-serif;padding:20px">
    <h2>❤️ তোমার ছবিগুলো</h2>
    <p>মোট ছবি: {{ photos|length }}</p>
    <a href="/logout">Logout</a>
    <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:12px">
    {% for p in photos %}
      <div><img src="/admin/photo/{{p}}" style="width:100%;border-radius:12px">
      <a href="/admin/photo/{{p}}" download>Download</a></div>
    {% endfor %}
    </div></body>
    """, photos=photos)

@app.route("/admin/photo/<path:name>")
@logged_in
def admin_photo(name):
    return send_from_directory(UPLOAD_DIR, name)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.errorhandler(413)
def too_large(e):
    return jsonify(error="একটি অনুরোধে সর্বোচ্চ ৮ MB ছবি পাঠানো যাবে"), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
