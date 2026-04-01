import sqlite3
conn = sqlite3.connect("database.db")
c = conn.cursor()
c.execute("SELECT id FROM bookings")
print(c.fetchall())
conn.close()
