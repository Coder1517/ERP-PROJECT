import sqlite3
import os

db_path = "database.db"

def get_db():
    return sqlite3.connect(db_path)

def clear_bookings():
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM bookings")
    c.execute("UPDATE sqlite_sequence SET seq = 0 WHERE name = 'bookings'")
    conn.commit()
    conn.close()

def add_booking(name):
    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO bookings(bus_id, passenger_name, travel_date) VALUES(1, ?, '2026-03-15')", (name,))
    new_id = c.lastrowid
    conn.commit()
    conn.close()
    return new_id

def delete_booking(booking_id):
    conn = get_db()
    c = conn.cursor()
    # Mocking the application logic
    c.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
    c.execute("UPDATE bookings SET id = id - 1 WHERE id > ?", (booking_id,))
    c.execute("SELECT MAX(id) FROM bookings")
    max_id = c.fetchone()[0] or 0
    c.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'bookings'", (max_id,))
    conn.commit()
    conn.close()

def print_bookings():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, passenger_name FROM bookings ORDER BY id")
    rows = c.fetchall()
    print("Current Bookings:", rows)
    c.execute("SELECT seq FROM sqlite_sequence WHERE name = 'bookings'")
    seq = c.fetchone()
    print("Current Sequence (last ID):", seq[0] if seq else "N/A")
    conn.close()

print("--- Initializing Test ---")
clear_bookings()
print_bookings()

print("\n--- Adding 3 Bookings ---")
add_booking("Alice")
add_booking("Bob")
add_booking("Charlie")
print_bookings()

print("\n--- Deleting Charlies (#3) ---")
delete_booking(3)
print_bookings()

print("\n--- Adding New Booking (Should be #3) ---")
id3 = add_booking("David")
print(f"New ID: {id3}")
print_bookings()

print("\n--- Deleting Bob (#2) ---")
delete_booking(2)
print("David should shift to #2")
print_bookings()

print("\n--- Adding New Booking (Should be #3) ---")
id3 = add_booking("Eve")
print(f"New ID: {id3}")
print_bookings()
