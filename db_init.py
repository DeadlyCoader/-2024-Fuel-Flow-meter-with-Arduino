import sqlite3

def init_db():
    conn = sqlite3.connect('fuel_flow.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS flow_data (
            id INTEGER PRIMARY KEY,
            flow_rate REAL,
            current_volume REAL,
            target_volume REAL
        )
    ''')
    # Insert the first row with default values if the table is empty
    c.execute('INSERT OR IGNORE INTO flow_data (id, flow_rate, current_volume, target_volume) VALUES (1, 0.0, 0.0, 0.5)')
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
