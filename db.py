import sqlite3

DB_PATH = "assistant.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    with open("schema.sql", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()


def run_write(sql, params=()):
    conn = get_connection()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def run_read(sql, params=()):
    conn = get_connection()
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def get_or_create_user(name):
    rows = run_read("SELECT id FROM users WHERE name = ?", (name,))
    if rows:
        return rows[0][0]
    return run_write("INSERT INTO users (name) VALUES (?)", (name,))


def new_conversation(user_id, title=None):
    return run_write(
        "INSERT INTO conversations (user_id, title) VALUES (?, ?)",
        (user_id, title))


def save_message(conversation_id, role, content):
    run_write(
        "INSERT INTO messages (conversation_id, role, content) "
        "VALUES (?, ?, ?)",
        (conversation_id, role, content))


def last_conversation(user_id):
    rows = run_read(
        "SELECT c.id FROM conversations c "
        "WHERE c.user_id = ? "
        "AND EXISTS (SELECT 1 FROM messages m WHERE m.conversation_id = c.id) "
        "ORDER BY c.id DESC LIMIT 1", (user_id,))
    return rows[0][0] if rows else None


def last_messages(conversation_id, n=10):
    rows = run_read(
        "SELECT role, content FROM messages WHERE conversation_id = ? "
        "ORDER BY id DESC LIMIT ?", (conversation_id, n))
    return rows[::-1]


def add_note(user_id, content, due_date=None):
    return run_write(
        "INSERT INTO notes (user_id, content, due_date) VALUES (?, ?, ?)",
        (user_id, content, due_date))


def list_notes(user_id):
    return run_read(
        "SELECT id, content, due_date FROM notes "
        "WHERE user_id = ? AND done = 0 ORDER BY due_date",
        (user_id,))


def mark_done(user_id, note_id):
    run_write("UPDATE notes SET done = 1 WHERE id = ? AND user_id = ?",
              (note_id, user_id))


def search_messages(user_id, word):
    return run_read(
        "SELECT m.created_at, m.role, m.content "
        "FROM messages m JOIN conversations c ON m.conversation_id = c.id "
        "WHERE c.user_id = ? AND m.content LIKE ?",
        (user_id, "%" + word + "%"))


def delete_conversation(conversation_id):
    run_write("DELETE FROM messages WHERE conversation_id = ?",
              (conversation_id,))
    run_write("DELETE FROM conversations WHERE id = ?",
              (conversation_id,))


def stats(user_id):
    per_role = run_read(
        "SELECT m.role, COUNT(*) FROM messages m "
        "JOIN conversations c ON m.conversation_id = c.id "
        "WHERE c.user_id = ? GROUP BY m.role", (user_id,))
    per_day = run_read(
        "SELECT DATE(m.created_at) AS day, COUNT(*) FROM messages m "
        "JOIN conversations c ON m.conversation_id = c.id "
        "WHERE c.user_id = ? GROUP BY day ORDER BY day", (user_id,))
    avg_len = run_read(
        "SELECT AVG(LENGTH(m.content)) FROM messages m "
        "JOIN conversations c ON m.conversation_id = c.id "
        "WHERE c.user_id = ?", (user_id,))
    return per_role, per_day, avg_len[0][0]