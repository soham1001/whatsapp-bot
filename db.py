import sqlite3
from contextlib import closing

def init_db():
    with closing(sqlite3.connect("bot.db")) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            wa_from TEXT PRIMARY KEY,
            opted_in INTEGER NOT NULL DEFAULT 1,
            last_inbound_at INTEGER
        );
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wa_to TEXT NOT NULL,
            type TEXT NOT NULL,
            body TEXT,
            content_sid TEXT,
            content_variables TEXT,
            scheduled_at INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'queued',
            error TEXT
        );
        """)
        db.commit()

def upsert_user(wa_from, opted_in=None, last_inbound_at=None):
    with sqlite3.connect("bot.db") as db:
        cur = db.cursor()
        cur.execute("SELECT wa_from FROM users WHERE wa_from = ?", (wa_from,))
        if cur.fetchone() is None:
            cur.execute("INSERT INTO users (wa_from, opted_in, last_inbound_at) VALUES (?, ?, ?)",
                        (wa_from, opted_in if opted_in is not None else 1, last_inbound_at))
        else:
            if opted_in is not None:
                cur.execute("UPDATE users SET opted_in = ? WHERE wa_from = ?", (opted_in, wa_from))
            if last_inbound_at is not None:
                cur.execute("UPDATE users SET last_inbound_at = ? WHERE wa_from = ?", (last_inbound_at, wa_from))
        db.commit()

def is_opted_in(wa_from):
    with sqlite3.connect("bot.db") as db:
        cur = db.cursor()
        cur.execute("SELECT opted_in FROM users WHERE wa_from = ?", (wa_from,))
        row = cur.fetchone()
        return row[0] == 1 if row else True

def queue_notification(wa_to, type_, body, content_sid, content_variables, scheduled_at):
    with sqlite3.connect("bot.db") as db:
        db.execute("""
            INSERT INTO notifications (wa_to, type, body, content_sid, content_variables, scheduled_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (wa_to, type_, body, content_sid, content_variables, scheduled_at))
        db.commit()

def fetch_due_notifications(now):
    with sqlite3.connect("bot.db") as db:
        cur = db.cursor()
        cur.execute("""
            SELECT * FROM notifications
            WHERE status = 'queued' AND scheduled_at <= ?
            ORDER BY scheduled_at ASC
            LIMIT 50
        """, (now,))
        return cur.fetchall()

def mark_notification_sent(id_):
    with sqlite3.connect("bot.db") as db:
        db.execute("UPDATE notifications SET status='sent', error=NULL WHERE id=?", (id_,))
        db.commit()

def mark_notification_failed(id_, error):
    with sqlite3.connect("bot.db") as db:
        db.execute("UPDATE notifications SET status='failed', error=? WHERE id=?", (str(error)[:1000], id_))
        db.commit()
