import sqlite3
import os

# Create a test database
db_name = "test_cancel.db"
if os.path.exists(db_name):
    os.remove(db_name)

conn = sqlite3.connect(db_name)
c = conn.cursor()

# Setup tables
c.execute("""
CREATE TABLE IF NOT EXISTS bookings(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bus_id INTEGER,
    seat_number INTEGER,
    passenger_name TEXT
)
""")

# Insert 4 bookings
for i in range(1, 5):
    c.execute("INSERT INTO bookings(bus_id, seat_number, passenger_name) VALUES(1, ?, ?)", (i, f"P{i}"))

conn.commit()

def print_bookings():
    c.execute("SELECT id, seat_number, passenger_name FROM bookings ORDER BY id ASC")
    print("Bookings:", c.fetchall())
    c.execute("SELECT * FROM sqlite_sequence WHERE name='bookings'")
    print("Sequence:", c.fetchone())

print("Initial state:")
print_bookings()

# Delete id=3
booking_id = 3
print(f"\nDeleting booking {booking_id}...")
c.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
c.execute("UPDATE bookings SET id = id - 1 WHERE id > ?", (booking_id,))

# Reset sequence
c.execute("SELECT MAX(id) FROM bookings")
max_id = c.fetchone()[0] or 0
c.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'bookings'", (max_id,))

conn.commit()

print("After deletion and re-indexing:")
print_bookings()

# Add a new booking
print("\nAdding new booking...")
c.execute("INSERT INTO bookings(bus_id, seat_number, passenger_name) VALUES(1, 5, 'P5')")
conn.commit()

print("Final state:")
print_bookings()

conn.close()
