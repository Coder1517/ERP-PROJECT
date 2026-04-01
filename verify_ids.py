import sqlite3
import os

db_path = "database.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

# Ensure we have a clean state for testing if needed, or just add test data
# Let's see what's currently there
c.execute("SELECT id FROM bookings")
print("Current IDs:", [r[0] for r in c.fetchall()])

# If there are fewer than 4, let's add some
c.execute("SELECT COUNT(*) FROM bookings")
count = c.fetchone()[0]
if count < 4:
    for i in range(count + 1, 5):
        c.execute("INSERT INTO bookings(bus_id, seat_number, passenger_name, travel_date) VALUES(1, ?, ?, '2026-03-15')", (i, f"Test {i}"))
    conn.commit()

c.execute("SELECT id, passenger_name FROM bookings ORDER BY id")
print("Before Deletion:", c.fetchall())

# Scenario: delete ID 3
target_id = 3
print(f"Deleting ID {target_id}...")
c.execute("DELETE FROM bookings WHERE id = ?", (target_id,))
c.execute("UPDATE bookings SET id = id - 1 WHERE id > ?", (target_id,))

# Re-sync sequence
c.execute("SELECT MAX(id) FROM bookings")
max_id = c.fetchone()[0] or 0
c.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'bookings'", (max_id,))
conn.commit()

c.execute("SELECT id, passenger_name FROM bookings ORDER BY id")
print("After Deletion (IDs updated):", c.fetchall())

# Add a NEW booking
print("Adding new booking...")
c.execute("INSERT INTO bookings(bus_id, seat_number, passenger_name, travel_date) VALUES(1, 99, 'Test New', '2026-03-15')")
conn.commit()

c.execute("SELECT id, passenger_name FROM bookings ORDER BY id")
print("Final State (New ID assigned):", c.fetchall())

conn.close()
