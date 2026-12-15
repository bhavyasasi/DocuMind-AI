
import sqlite3
import json


# Connect to SQLite database
def get_connection():
    conn = sqlite3.connect("documind.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database tables
def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # Chat table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Messages table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER,
            role TEXT,
            content TEXT,
            source_pages TEXT,
            FOREIGN KEY (chat_id) REFERENCES chats(id)
        )
    """)

    # Add document storage columns to existing chats table
    cursor.execute("PRAGMA table_info(chats)")
    columns = [column["name"] for column in cursor.fetchall()]

    if "pdf_path" not in columns:
        cursor.execute(
            "ALTER TABLE chats ADD COLUMN pdf_path TEXT"
        )

    if "chunks_path" not in columns:
        cursor.execute(
            "ALTER TABLE chats ADD COLUMN chunks_path TEXT"
        )

    if "index_path" not in columns:
        cursor.execute(
            "ALTER TABLE chats ADD COLUMN index_path TEXT"
        )

    conn.commit()
    conn.close()


# Create a new chat
def create_chat(title):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO chats (title) VALUES (?)",
        (title,)
    )

    chat_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return chat_id


# Save a message
def save_message(chat_id, role, content, source_pages=None):

    conn = get_connection()
    cursor = conn.cursor()

    pages = json.dumps(source_pages or [])

    cursor.execute("""
        INSERT INTO messages
        (chat_id, role, content, source_pages)
        VALUES (?, ?, ?, ?)
    """, (chat_id, role, content, pages))

    conn.commit()
    conn.close()


# Get messages from a chat
def get_messages(chat_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, content, source_pages
        FROM messages
        WHERE chat_id = ?
        ORDER BY id
    """, (chat_id,))

    messages = cursor.fetchall()

    conn.close()

    result = []

    for message in messages:
        result.append({
            "role": message["role"],
            "content": message["content"],
            "source_pages": json.loads(
                message["source_pages"] or "[]"
            )
        })

    return result


# Get all chat conversations
def get_all_chats():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, created_at
        FROM chats
        ORDER BY id DESC
    """)

    chats = cursor.fetchall()

    conn.close()

    return chats


# Save document file paths for a chat
def update_chat_files(chat_id, pdf_path, chunks_path, index_path):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE chats
        SET pdf_path = ?, chunks_path = ?, index_path = ?
        WHERE id = ?
    """, (pdf_path, chunks_path, index_path, chat_id))

    conn.commit()
    conn.close()


# Get document file paths for a chat
def get_chat_files(chat_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT pdf_path, chunks_path, index_path
        FROM chats
        WHERE id = ?
    """, (chat_id,))

    result = cursor.fetchone()

    conn.close()

    return result
