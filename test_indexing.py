import sqlite3
import os

db_path = "database.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

def get_list():
    c.execute("SELECT id, passenger_name FROM bookings ORDER BY id")
    return c.fetchall()

print("--- Testing ID Re-indexing (1,2,3,4 -> Delete 3 -> 1,2,3) ---")

# 1. Create 4 bookings
for i in range(1, 5):
    c.execute("INSERT INTO bookings(bus_id, seat_number, passenger_name, travel_date) VALUES(1, ?, ?, '2026-03-15')", (i, f"Passenger {i}"))
conn.commit()
print("Initial state:", get_list())

# 2. Simulate the cancellation of ID 3 (this mirrors the logic in app.py)
target_id = 3
print(f"\n[Action] Deleting ID {target_id}...")

# Logic from app.py:
c.execute("DELETE FROM bookings WHERE id = ?", (target_id,))
c.execute("UPDATE bookings SET id = id - 1 WHERE id > ?", (target_id,))
c.execute("SELECT MAX(id) FROM bookings")
max_id = c.fetchone()[0] or 0
c.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'bookings'", (max_id,))
conn.commit()

current_list = get_list()
print("State after deletion:", current_list)

# Verify re-indexing
expected_after = [(1, 'Passenger 1'), (2, 'Passenger 2'), (3, 'Passenger 4')]
if current_list == expected_after:
    print("✅ RE-INDEXING SUCCESS: ID 4 became ID 3 correctly.")
else:
    print("❌ RE-INDEXING FAILED.")

# 3. Add a NEW booking to see if it becomes ID 4
print("\n[Action] Adding a new booking...")
c.execute("INSERT INTO bookings(bus_id, seat_number, passenger_name, travel_date) VALUES(7, 10, 'New Passenger', '2026-03-15')")
conn.commit()

final_list = get_list()
print("Final state:", final_list)

if final_list[-1][0] == 4:
    print("✅ SEQUENTIAL ID SUCCESS: New booking correctly assigned ID 4.")
else:
    print("❌ SEQUENTIAL ID FAILED.")

conn.close()
