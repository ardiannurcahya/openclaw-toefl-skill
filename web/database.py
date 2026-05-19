import sqlite3, json, os, time

DB_PATH = 'data/toefl.db'

def get_db():
    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            section TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            percentage REAL NOT NULL,
            details TEXT,
            created_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            section TEXT NOT NULL,
            state TEXT NOT NULL,
            timestamp REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS results_full (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            sections_data TEXT NOT NULL,
            total_score INTEGER,
            created_at REAL NOT NULL
        );
    ''')
    conn.commit()
    conn.close()

def save_session(section, state_dict):
    conn = get_db()
    conn.execute('DELETE FROM sessions')  # only one active session
    conn.execute('INSERT INTO sessions (section, state, timestamp) VALUES (?, ?, ?)',
                 (section, json.dumps(state_dict), time.time()))
    conn.commit()
    conn.close()

def load_session():
    conn = get_db()
    row = conn.execute('SELECT * FROM sessions ORDER BY id DESC LIMIT 1').fetchone()
    conn.close()
    if row:
        return {'section': row['section'], 'state': json.loads(row['state']), 'timestamp': row['timestamp']}
    return None

def clear_session():
    conn = get_db()
    conn.execute('DELETE FROM sessions')
    conn.commit()
    conn.close()

def save_result(date, section, score, total, percentage, details_dict):
    conn = get_db()
    conn.execute('INSERT INTO results (date, section, score, total, percentage, details, created_at) VALUES (?,?,?,?,?,?,?)',
                 (date, section, score, total, percentage, json.dumps(details_dict), time.time()))
    conn.commit()
    conn.close()

def get_history():
    conn = get_db()
    rows = conn.execute('SELECT * FROM results ORDER BY created_at DESC LIMIT 50').fetchall()
    conn.close()
    return [dict(r) for r in rows]
