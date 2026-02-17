import sqlite3
import os
from datetime import datetime

DB_PATH = "storage/document_registry.db"

def init_registry():
    os.makedirs("storage", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            file_hash TEXT PRIMARY KEY,
            filename TEXT,
            file_type TEXT,
            indexed_at TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

def register_document(file_hash, filename, file_type):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO documents
        VALUES (?, ?, ?, ?)
    """, (file_hash, filename, file_type, datetime.now()))

    conn.commit()
    conn.close()

def remove_document(file_hash):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM documents WHERE file_hash = ?", (file_hash,))
    conn.commit()
    conn.close()

def get_all_documents():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT file_hash, filename FROM documents")
    rows = cursor.fetchall()
    conn.close()
    return rows

def document_exists(file_hash):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM documents WHERE file_hash = ?", (file_hash,))
    exists = cursor.fetchone()
    conn.close()
    return exists is not None
