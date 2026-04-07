import sqlite3

conn = sqlite3.connect('database.db')
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS logs (
    username TEXT,
    password TEXT,
    ip TEXT,
    time TEXT
)
''')

conn.commit()
conn.close()

print("Database ready!")
