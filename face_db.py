import sqlite3
import pickle
import numpy as np
from datetime import datetime

import config


def get_conn():
    conn = sqlite3.connect(config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS people (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL DEFAULT 'Unknown',
            face_encoding BLOB NOT NULL,
            face_image_path TEXT,
            first_seen TEXT NOT NULL,
            last_seen TEXT NOT NULL,
            is_registered INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_id INTEGER NOT NULL,
            timestamp TEXT NOT NULL,
            snapshot_path TEXT,
            confidence REAL,
            FOREIGN KEY (person_id) REFERENCES people(id)
        );
    """)
    conn.close()


def save_face_encoding(encoding: np.ndarray, face_image_path: str = None) -> int:
    conn = get_conn()
    now = datetime.now().isoformat()
    cursor = conn.execute(
        "INSERT INTO people (face_encoding, face_image_path, first_seen, last_seen) VALUES (?, ?, ?, ?)",
        (pickle.dumps(encoding), face_image_path, now, now),
    )
    person_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return person_id


def update_person_name(person_id: int, name: str):
    conn = get_conn()
    conn.execute("UPDATE people SET name = ?, is_registered = 1 WHERE id = ?", (name, person_id))
    conn.commit()
    conn.close()


def update_last_seen(person_id: int):
    conn = get_conn()
    conn.execute("UPDATE people SET last_seen = ? WHERE id = ?", (datetime.now().isoformat(), person_id))
    conn.commit()
    conn.close()


def log_event(person_id: int, snapshot_path: str = None, confidence: float = 0.0):
    conn = get_conn()
    conn.execute(
        "INSERT INTO events (person_id, timestamp, snapshot_path, confidence) VALUES (?, ?, ?, ?)",
        (person_id, datetime.now().isoformat(), snapshot_path, confidence),
    )
    conn.commit()
    conn.close()


def get_all_people():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM people ORDER BY last_seen DESC").fetchall()
    conn.close()
    return rows


def get_unregistered_people():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM people WHERE is_registered = 0 ORDER BY first_seen DESC").fetchall()
    conn.close()
    return rows


def get_person(person_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM people WHERE id = ?", (person_id,)).fetchone()
    conn.close()
    return row


def get_events(person_id: int = None, limit: int = 50):
    conn = get_conn()
    if person_id:
        rows = conn.execute(
            "SELECT e.*, p.name FROM events e JOIN people p ON e.person_id = p.id WHERE e.person_id = ? ORDER BY e.timestamp DESC LIMIT ?",
            (person_id, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT e.*, p.name FROM events e JOIN people p ON e.person_id = p.id ORDER BY e.timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
    conn.close()
    return rows


def get_all_known_encodings():
    conn = get_conn()
    rows = conn.execute("SELECT id, name, face_encoding FROM people").fetchall()
    conn.close()
    people = []
    for row in rows:
        encoding = pickle.loads(row["face_encoding"])
        people.append({
            "id": row["id"],
            "name": row["name"],
            "encoding": encoding,
        })
    return people


def delete_person(person_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM events WHERE person_id = ?", (person_id,))
    conn.execute("DELETE FROM people WHERE id = ?", (person_id,))
    conn.commit()
    conn.close()
