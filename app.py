
from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Database connection
def get_db_connection():
    conn = sqlite3.connect("notes.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# GET: Retrieve all notes
@app.route("/api/notes", methods=["GET"])
def get_notes():
    conn = get_db_connection()

    notes = conn.execute(
        "SELECT * FROM notes ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return jsonify([dict(note) for note in notes])


# POST: Save a new note
@app.route("/api/notes", methods=["POST"])
def save_note():
    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title or not content:
        return jsonify({
            "error": "Title and content are required"
        }), 400

    created_at = datetime.now().strftime(
        "%d-%m-%Y %I:%M %p"
    )

    conn = get_db_connection()

    cursor = conn.execute(
        """INSERT INTO notes
        (title, content, created_at)
        VALUES (?, ?, ?)""",
        (title, content, created_at)
    )

    conn.commit()
    note_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "message": "Note saved successfully!",
        "id": note_id
    }), 201

# Update an existing note
@app.route("/api/notes/<int:note_id>", methods=["PUT"])
def update_note(note_id):

    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title or not content:
        return jsonify({"error": "Title and content are required"}), 400

    conn = get_db_connection()

    cursor = conn.execute(
        "UPDATE notes SET title = ?, content = ? WHERE id = ?",
        (title, content, note_id)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Note not found"}), 404

    return jsonify({"message": "Note updated successfully!"})


# Delete an existing note
@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):

    conn = get_db_connection()

    cursor = conn.execute(
        "DELETE FROM notes WHERE id = ?",
        (note_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Note not found"}), 404

    return jsonify({
        "message": "Note deleted successfully!"
    }), 200

if __name__ == "__main__":
    create_table()
    print("LIVE ROUTES:", app.url_map)
    app.run(
        host="127.0.0.1",
        port=5002,
        debug=True,
        use_reloader=False
    )
