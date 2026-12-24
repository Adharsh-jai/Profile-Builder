
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import sqlite3
import os
import uuid

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
DATABASE = "profiles.db"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            job TEXT,
            bio TEXT,
            photo TEXT
        )
    """)
    conn.commit()
    conn.close()


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def save_photo(file):
    if not file or not file.filename:
        return None

    if not allowed_file(file.filename):
        return None

    extension = secure_filename(file.filename).rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{extension}"
    file.save(os.path.join(UPLOAD_FOLDER, filename))

    return filename


def delete_photo(filename):
    if filename:
        path = os.path.join(UPLOAD_FOLDER, filename)
        if os.path.isfile(path):
            os.remove(path)


def profile_data(row):
    data = dict(row)
    if data["photo"]:
        data["photo"] = "/uploads/" + data["photo"]
    return data


# Frontend
@app.route("/")
def home():
    return send_from_directory(".", "index.html")


# Serve uploaded photos
@app.route("/uploads/<filename>")
def uploaded_photo(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


# READ: Get all profiles
@app.route("/api/profiles", methods=["GET"])
def get_profiles():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM profiles ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return jsonify([profile_data(row) for row in rows])


# CREATE: Add a profile
@app.route("/api/profiles", methods=["POST"])
def create_profile():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400

    photo = save_photo(request.files.get("photo"))

    if request.files.get("photo") and request.files["photo"].filename and not photo:
        return jsonify({"error": "Invalid photo format"}), 400

    conn = get_db()
    conn.execute("""
        INSERT INTO profiles (name, email, phone, job, bio, photo)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        name,
        email,
        request.form.get("phone", ""),
        request.form.get("job", ""),
        request.form.get("bio", ""),
        photo
    ))
    conn.commit()
    conn.close()

    return jsonify({"message": "Profile created successfully"}), 201


# UPDATE: Edit a profile
@app.route("/api/profiles/<int:profile_id>", methods=["PUT"])
def update_profile(profile_id):
    conn = get_db()

    old = conn.execute(
        "SELECT * FROM profiles WHERE id = ?", (profile_id,)
    ).fetchone()

    if not old:
        conn.close()
        return jsonify({"error": "Profile not found"}), 404

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()

    if not name or not email:
        conn.close()
        return jsonify({"error": "Name and email are required"}), 400

    photo = old["photo"]
    uploaded = request.files.get("photo")

    if uploaded and uploaded.filename:
        new_photo = save_photo(uploaded)

        if not new_photo:
            conn.close()
            return jsonify({"error": "Invalid photo format"}), 400

        delete_photo(photo)
        photo = new_photo

    conn.execute("""
        UPDATE profiles
        SET name=?, email=?, phone=?, job=?, bio=?, photo=?
        WHERE id=?
    """, (
        name,
        email,
        request.form.get("phone", ""),
        request.form.get("job", ""),
        request.form.get("bio", ""),
        photo,
        profile_id
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Profile updated successfully"})


# DELETE: Remove a profile
@app.route("/api/profiles/<int:profile_id>", methods=["DELETE"])
def delete_profile(profile_id):
    conn = get_db()

    row = conn.execute(
        "SELECT photo FROM profiles WHERE id = ?", (profile_id,)
    ).fetchone()

    if not row:
        conn.close()
        return jsonify({"error": "Profile not found"}), 404

    conn.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))
    conn.commit()
    conn.close()

    delete_photo(row["photo"])

    return jsonify({"message": "Profile deleted successfully"})


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "Photo must be 5 MB or smaller"}), 413


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
