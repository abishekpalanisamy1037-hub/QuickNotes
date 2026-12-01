
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__)


# Database connection
def get_db_connection():
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    return psycopg2.connect(
        database_url,
        sslmode="require",
        cursor_factory=RealDictCursor
    )


# Create database table
def create_table():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
        conn.commit()
    finally:
        conn.close()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# GET: Retrieve all notes
@app.route("/api/notes", methods=["GET"])
def get_notes():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM notes ORDER BY id DESC")
            notes = cursor.fetchall()
        return jsonify(notes)
    finally:
        conn.close()


# POST: Save a new note
@app.route("/api/notes", methods=["POST"])
def save_note():
    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title or not content:
        return jsonify({"error": "Title and content are required"}), 400

    created_at = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO notes (title, content, created_at)
                VALUES (%s, %s, %s)
                RETURNING id
            """, (title, content, created_at))

            note_id = cursor.fetchone()["id"]

        conn.commit()
        return jsonify({
            "message": "Note saved successfully!",
            "id": note_id
        }), 201
    finally:
        conn.close()


# PUT: Update an existing note
@app.route("/api/notes/<int:note_id>", methods=["PUT"])
def update_note(note_id):
    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title or not content:
        return jsonify({"error": "Title and content are required"}), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                UPDATE notes
                SET title = %s, content = %s
                WHERE id = %s
            """, (title, content, note_id))

            updated = cursor.rowcount

        conn.commit()

        if updated == 0:
            return jsonify({"error": "Note not found"}), 404

        return jsonify({"message": "Note updated successfully!"})
    finally:
        conn.close()


# DELETE: Delete an existing note
@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "DELETE FROM notes WHERE id = %s",
                (note_id,)
            )
            deleted = cursor.rowcount

        conn.commit()

        if deleted == 0:
            return jsonify({"error": "Note not found"}), 404

        return jsonify({"message": "Note deleted successfully!"})
    finally:
        conn.close()


# Initialize database when application starts
create_table()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5002)),
        debug=False
    )
