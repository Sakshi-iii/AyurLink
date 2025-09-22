import sqlite3
import json

DB_PATH = "../index/namaste.db"
CS_JSON = "../output/CodeSystem-NAMASTE.json"

def create_table():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("CREATE VIRTUAL TABLE IF NOT EXISTS terms USING fts5(code, display, definition);")
    conn.commit()
    return conn

def ingest(conn):
    with open(CS_JSON, encoding="utf-8") as f:
        cs = json.load(f)
    rows = [(c["code"], c["display"], c.get("definition","")) for c in cs["concept"]]
    cur = conn.cursor()
    cur.executemany("INSERT INTO terms VALUES (?, ?, ?)", rows)
    conn.commit()
    print(f"Inserted {len(rows)} rows")

def search(conn, query):
    cur = conn.cursor()
    cur.execute("SELECT code, display FROM terms WHERE terms MATCH ?", (query,))
    return cur.fetchall()

if __name__ == "__main__":
    conn = create_table()
    ingest(conn)
    print(search(conn, "fever"))
