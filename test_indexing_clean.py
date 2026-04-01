import sqlite3
import os

db_path = "database.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

# RESET EVERYTHING FOR A CLEAN TEST
c.execute("DELETE FROM bookings")
c.execute("UPDATE sqlite_sequence SET seq = 0 WHERE name = 'bookings'")
conn.commit()

def get_list():
    c.execute("SELECT id, passenger_name FROM bookings ORDER BY id")
    return c.fetchall()

print("--- STARTING CLEAN TEST ---")

# 1. Create 4 bookings (should get ids 1, 2, 3, 4)
for i in range(1, 5):
    c.execute("INSERT INTO bookings(bus_id, seat_number, passenger_name, travel_date) VALUES(1, ?, ?, '2026-03-15')", (i, f"Passenger {i}"))
conn.commit()
print("Initial state (1,2,3,4):", get_list())

# 2. Simulate cancellation of ID 3
target_id = 3
print(f"\n[Action] Deleting ID {target_id}...")

# LOGIC FROM APP.PY
c.execute("DELETE FROM bookings WHERE id = ?", (target_id,))
c.execute("UPDATE bookings SET id = id - 1 WHERE id > ?", (target_id,))
c.execute("SELECT MAX(id) FROM bookings")
max_id_row = c.fetchone()
max_id = max_id_row[0] if max_id_row and max_id_row[0] is not None else 0
c.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'bookings'", (max_id,))
conn.commit()

current_list = get_list()
print("State after deletion (should be 1,2,3):", current_list)

# 3. Add a NEW booking
print("\n[Action] Adding a new booking (should become ID 4)...")
c.execute("INSERT INTO bookings(bus_id, seat_number, passenger_name, travel_date) VALUES(1, 99, 'New Guy', '2026-03-15')")
conn.commit()

final_list = get_list()
print("Final state:", final_list)

# VALIDATION
ids = [row[0] for row in final_list]
if ids == [1, 2, 3, 4]:
    print("\n✅ TEST PASSED: IDs are perfectly sequential (1, 2, 3, 4)")
else:
    print("\n❌ TEST FAILED: IDs are not 1, 2, 3, 4. Got:", ids)

conn.close()
