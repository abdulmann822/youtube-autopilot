import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "autopilot.db"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            kind TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            tags TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'planned',
            youtube_video_id TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)
        existing = {row["name"] for row in con.execute("PRAGMA table_info(jobs)")}
        if "script" not in existing:
            con.execute("ALTER TABLE jobs ADD COLUMN script TEXT NOT NULL DEFAULT ''")
        if "language" not in existing:
            con.execute("ALTER TABLE jobs ADD COLUMN language TEXT NOT NULL DEFAULT 'English'")

def add_job(topic, kind, title, description, tags, script="", language="English"):
    with connect() as con:
        con.execute(
            """INSERT INTO jobs(topic,kind,title,description,tags,script,language)
               VALUES(?,?,?,?,?,?,?)""",
            (topic, kind, title, description, tags, script, language)
        )

def get_jobs():
    with connect() as con:
        return con.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()

def get_job(job_id):
    with connect() as con:
        return con.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()

def update_job(job_id, status, video_id=None):
    with connect() as con:
        con.execute(
            "UPDATE jobs SET status=?, youtube_video_id=? WHERE id=?",
            (status, video_id, job_id)
        )
