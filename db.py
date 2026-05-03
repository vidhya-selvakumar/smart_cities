import sqlite3

def connect():
    return sqlite3.connect("smartcity.db")

def init_db():
    conn = connect()
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    );

    CREATE TABLE IF NOT EXISTS households (id INTEGER PRIMARY KEY, name TEXT, members TEXT);
    CREATE TABLE IF NOT EXISTS visitors (id INTEGER PRIMARY KEY, name TEXT, purpose TEXT);
    CREATE TABLE IF NOT EXISTS staff (id INTEGER PRIMARY KEY, name TEXT, role TEXT);
    CREATE TABLE IF NOT EXISTS parking (id INTEGER PRIMARY KEY, slot TEXT, status TEXT);
    CREATE TABLE IF NOT EXISTS gym (id INTEGER PRIMARY KEY, name TEXT, usage TEXT);
    CREATE TABLE IF NOT EXISTS pool (id INTEGER PRIMARY KEY, name TEXT, shift TEXT);
    CREATE TABLE IF NOT EXISTS hall (id INTEGER PRIMARY KEY, name TEXT, booking TEXT);
    CREATE TABLE IF NOT EXISTS garden (id INTEGER PRIMARY KEY, name TEXT, maintenance TEXT);
    """)

    cur.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1,'admin','admin123')")

    conn.commit()
    conn.close()