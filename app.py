#!/usr/bin/env python3

import os
import uuid
import sqlite3
from flask import Flask, request, jsonify, send_file, Response, send_from_directory
from werkzeug.utils import secure_filename
from mimetypes import guess_type
from flask_cors import CORS

# ------------ CONFIG -------------
UPLOAD_DIR = "cloud_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

MAX_BYTES = 1024 * 1024 * 1024 * 1  # 1GB
CLIENT_FILE = "cloudstorage.html"
DB_FILE = "mydatabase.db"

# ----------------------------------

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_BYTES
CORS(app)

# ------------ DATABASE -------------

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row 
    return conn

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uuid TEXT UNIQUE,
        original_name TEXT,
        storage_path TEXT,
        mime TEXT,
        size INTEGER,
        owner TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()

init_db()

# ----------------------------------

@app.route("/")
def index():
    if os.path.exists(CLIENT_FILE):
        return send_from_directory(".", CLIENT_FILE)
    return "<div style='text-align: center;'><h1>Server Running 🚀</h1></div>"

# ------------ UPLOAD --------------

@app.route("/upload", methods=["POST", "OPTIONS"])
def upload():
    if request.method == "OPTIONS":
        return ("", 200)

    owner = request.headers.get("X-User", "anonymous")

    files = request.files.getlist("file") or request.files.getlist("filename")

    if not files:
        return jsonify({"error": "no files uploaded"}), 400

    uploaded_files = []

    # create user folder safely
    user_folder = os.path.join(UPLOAD_DIR, owner)
    os.makedirs(user_folder, exist_ok=True)

    for file in files:
        if not file or file.filename == "":
            continue

        orig_name = secure_filename(file.filename)
        file_uuid = uuid.uuid4().hex

        ext = "." + orig_name.rsplit(".", 1)[-1] if "." in orig_name else ""
        
        storage_name = f"{file_uuid}{ext}"

        storage_path = os.path.join(user_folder, storage_name)

        try:
            file.save(storage_path)

            size = os.path.getsize(storage_path)
            mime = file.mimetype or guess_type(orig_name)[0] or "application/octet-stream"

            conn = get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO files (uuid, original_name, storage_path, mime, size, owner) VALUES (?,?,?,?,?,?)",
                (file_uuid, orig_name, storage_path, mime, size, owner),
            )
            conn.commit()
            cur.close()
            conn.close()

            uploaded_files.append({
                "uuid": file_uuid,
                "name": orig_name,
                "size": size
            })

            app.logger.info(f"Uploaded {orig_name}")

        except Exception as e:
            app.logger.error(f"Upload failed: {e}")

    return jsonify({
        "status": "ok",
        "count": len(uploaded_files),
        "files": uploaded_files
    }), 201

# ------------ LIST FILES ------------

@app.route("/files", methods=["GET"])
def list_files():
    owner = request.args.get("owner")

    conn = get_db()
    cur = conn.cursor()

    if owner:
        cur.execute("SELECT * FROM files WHERE owner=? ORDER BY created_at DESC", (owner,))
    else:
        cur.execute("SELECT * FROM files ORDER BY created_at DESC LIMIT 200")

    rows = [dict(row) for row in cur.fetchall()]

    cur.close()
    conn.close()

    return jsonify(rows)

# ------------ DOWNLOAD ------------

@app.route("/download/<file_uuid>")
def download(file_uuid):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM files WHERE uuid=?", (file_uuid,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        return jsonify({"error": "not found"}), 404

    path = row["storage_path"]

    if not os.path.exists(path):
        return jsonify({"error": "file missing"}), 404

    return send_file(path, as_attachment=True, download_name=row["original_name"])

# ------------ STREAM ------------

@app.route("/stream/<file_uuid>")
def stream(file_uuid):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM files WHERE uuid=?", (file_uuid,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        return jsonify({"error": "not found"}), 404

    path = row["storage_path"]

    if not os.path.exists(path):
        return jsonify({"error": "file missing"}), 404

    range_header = request.headers.get("Range", None)

    if not range_header:
        return send_file(path)

    size = os.path.getsize(path)
    byte1, byte2 = 0, None

    m = range_header.replace("bytes=", "").split("-")
    if m[0]:
        byte1 = int(m[0])
    if len(m) > 1 and m[1]:
        byte2 = int(m[1])

    length = size - byte1 if byte2 is None else byte2 - byte1 + 1

    with open(path, "rb") as f:
        f.seek(byte1)
        data = f.read(length)

    rv = Response(data, 206, mimetype=row["mime"])
    rv.headers.add("Content-Range", f"bytes {byte1}-{byte1+length-1}/{size}")

    return rv

# ------------ DELETE ------------

@app.route("/delete/<file_uuid>", methods=["DELETE"])
def delete(file_uuid):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM files WHERE uuid=?", (file_uuid,))
    row = cur.fetchone()

    if not row:
        cur.close()
        conn.close()
        return jsonify({"error": "not found"}), 404

    try:
        if os.path.exists(row["storage_path"]):
            os.remove(row["storage_path"])
    except:
        pass

    cur.execute("DELETE FROM files WHERE uuid=?", (file_uuid,))
    conn.commit()

    cur.close()
    conn.close()

    return jsonify({"status": "deleted"})

# ------------ RUN SERVER ------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)