from flask import Flask, render_template, request, session, redirect, url_for
import sqlite3
import random
from datetime import datetime

app = Flask(__name__)
app.secret_key = "tripbus_premium_security_key_2024"

def get_db():
    return sqlite3.connect("database.db")

def init_db():
    conn = get_db()
    c = conn.cursor()

    # Create tables if they don't exist
    c.execute("""
    CREATE TABLE IF NOT EXISTS buses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        source TEXT,
        destination TEXT,
        departure_time TEXT,
        arrival_time TEXT,
        duration TEXT,
        price INTEGER,
        total_seats INTEGER,
        bus_type TEXT,
        rating REAL,
        amenities TEXT,
        is_tourist_bus INTEGER DEFAULT 0,
        boarding_points TEXT DEFAULT 'Main Stand, City Center',
        dropping_points TEXT DEFAULT 'Main Stand, City Center',
        travel_date TEXT
    )
    """)
    
    c.execute("""
    CREATE TABLE IF NOT EXISTS bookings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bus_id INTEGER,
        seat_number INTEGER,
        passenger_name TEXT,
        passenger_age INTEGER,
        gender TEXT,
        travel_date TEXT
    )
    """)

    c.execute("SELECT COUNT(*) FROM buses")
    if c.fetchone()[0] == 0:
        buses = [
            # Thane to Pune
            # Thane to Pune
            ("TripBus Connect", "Thane", "Pune", "06:00 AM", "09:30 AM", "3h 30m", 450, 40, "Premium Double Decker Seater", 4.2, "Charging Point, Water, Snacks", 0, "Teen Haath Naka, Majiwada, Nitin Company, Cadbury Junction, Louis Wadi, Mulund Check Post, Viviana Mall, Kapurbawdi", "Wakad, Hinjewadi, Baner, Balewadi Phata, Chandni Chowk, Kothrud, Swargate, Pune Station"),
            ("MSRTC Shivneri", "Thane", "Pune", "07:30 AM", "11:00 AM", "3h 30m", 575, 42, "Premium Volvo AC", 4.8, "Water, Newspaper, Snack", 0, "Vandana Talkies, Cadbury Junction, Teen Haath Naka, Nitin Company, Majiwada, Golden Dyes, Kalwa Naka", "Hinjewadi Phase 1, Hinjewadi Phase 3, Wakad, Shivajinagar, Swargate, Deccan, Pune Station"),
            ("Purple Metrolink", "Thane", "Pune", "10:00 AM", "01:30 PM", "3h 30m", 550, 30, "AC Sleeper (2+1)", 4.5, "WiFi, Charging, Water", 0, "Majiwada, Nitin Company, Teen Haath Naka, Mulund East, Anand Nagar, Kasarvadavali, Ghodbunder", "Wakad, Hinjewadi, Katraj, Warje, Chandni Chowk, Bavdhan, Kothrud"),
            ("Neeta Travels", "Thane", "Pune", "02:00 PM", "05:30 PM", "3h 30m", 600, 30, "AC Sleeper (1+1)", 4.6, "Blanket, WiFi", 0, "Kapurbawdi, Balkum, Majiwada, Cadbury, Teen Haath Naka, Mulund Check Post, Kalwa", "Lonavala, Pune Station, Deccan, Swargate, Katraj, Bibwewadi"),
            ("Prasanna Purple", "Thane", "Pune", "08:00 PM", "11:30 PM", "3h 30m", 500, 40, "Non-AC Seater", 3.9, "Water", 0, "Teen Haath Naka, Mulund Check Post, Majiwada, Nitin Company, Louis Wadi, Kalwa Naka, Manpada", "Hadapsar, Viman Nagar, Kharadi, Wagholi, Magarpatta City, Yerwada, Pune Station"),
            ("VRL Travels", "Thane", "Pune", "11:00 PM", "02:30 AM", "3h 30m", 700, 30, "AC Sleeper", 4.3, "Pillow, Water", 0, "Cidco Stand, Kalwa, Majiwada, Teen Haath Naka, Louis Wadi, Cadbury Junction, Anand Nagar", "Baner, Balewadi Phata, Wakad, Hinjewadi, Pashan, Chandni Chowk"),

            # Mumbai to Pune
            ("Shivneri Bluebird", "Mumbai", "Pune", "09:00 AM", "12:30 PM", "3h 30m", 590, 40, "Luxury Volvo AC Double Decker", 4.9, "Water, Snack, Charging", 0, "Dadar East, Sion, Chembur, Vashi, Nerul, Belapur, Kharghar, Panvel", "Wakad, Chandni Chowk, Swargate, Pune Station, Shivajinagar, Deccan, Hadapsar"),
            ("Zingbus", "Mumbai", "Pune", "01:00 PM", "04:30 PM", "3h 30m", 520, 36, "Premium AC Seater", 4.4, "WiFi, GPS", 0, "Borivali West, Andheri East, Bandra, Sion, Vashi, Nerul, Belapur, Kalamboli", "Pimpri, Chinchwad, Wakad, Hinjewadi, Baner, Balewadi, Swargate"),
            ("Intercity SmartBus", "Mumbai", "Pune", "04:30 PM", "08:00 PM", "3h 30m", 650, 30, "AC Sleeper", 4.7, "CCTV, Clean Linen", 0, "Sion Circle, Maitri Park, Panvel, Vashi Hwy, Chembur Diamond Garden, Dadar TT", "Lonavala, Katraj, Swargate, Pune Station, Viman Nagar, Magarpatta"),

            # Pune to Nagpur
            ("Humsafar Travels", "Pune", "Nagpur", "07:30 PM", "07:30 AM", "12h 00m", 1350, 30, "AC Sleeper (2+1)", 4.7, "WiFi, Pillow, Blanket", 0, "Sangamwadi, Yerada, Viman Nagar, Wagholi, Shikrapur, Ranjangaon, Ahmednagar", "Nagpur Station, Ganeshpeth, Amravati Road, Wardha Road, Butibori, Wadi"),
            ("VRL Travels", "Pune", "Nagpur", "08:00 PM", "08:00 AM", "12h 00m", 1400, 30, "AC Sleeper", 4.4, "Water, SOS", 0, "Wakad, Hinjewadi, Baner, Balewadi Phata, Chandni Chowk, Swargate, Pune Station", "Nagpur City, Dharampeth, Sadar, Sitabuldi, Manish Nagar, Somalwada"),

            # Tourist Tours
            ("Mumbai Heritage Tour", "Mumbai", "Full Day City Tour", "09:00 AM", "06:00 PM", "9h", 1200, 20, "Open Roof Double Decker", 4.9, "Guide, Water, Snacks", 1, "Gateway of India, Marine Drive, Taj Hotel", "CST Station, Dadar TT, Colaba"),
            ("Bangalore Green Tour", "Bangalore", "Garden City Tour", "08:30 AM", "04:30 PM", "8h", 1000, 25, "Luxury AC Coach", 4.7, "Guide, Lunch, WiFi", 1, "MG Road Metro, Cubbon Park, Indiranagar", "Lalbagh, Bannerghatta, Electronic City"),
            ("Pune Ganpati Tour", "Pune", "Ashtavinayak Tour", "06:00 AM", "10:00 PM", "16h", 2500, 30, "Luxury AC Seater", 4.8, "Guide, Breakfast, Dinner", 1, "Pune Station, Shivajinagar, Swargate", "Deccan Gymkhana, Kothrud, Yerwada")
        ]
        c.executemany(
            "INSERT INTO buses(name, source, destination, departure_time, arrival_time, duration, price, total_seats, bus_type, rating, amenities, is_tourist_bus, boarding_points, dropping_points) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            buses
        )

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT DISTINCT source FROM buses WHERE is_tourist_bus=0")
    sources = sorted([row[0] for row in c.fetchall()])
    c.execute("SELECT DISTINCT destination FROM buses WHERE is_tourist_bus=0")
    destinations = sorted([row[0] for row in c.fetchall()])
    
    # Get Tourist Tours
    c.execute("SELECT * FROM buses WHERE is_tourist_bus=1")
    tours = c.fetchall()
    conn.close()
    
    current_date = datetime.now().strftime('%Y-%m-%d')
    return render_template("index.html", 
                         sources=sources, 
                         destinations=destinations, 
                         current_date=current_date,
                         tours=tours)

@app.route("/search", methods=["POST"])
def search():
    source = request.form.get("source")
    destination = request.form.get("destination")
    date = request.form.get("date")
    
    if not date:
        date = datetime.now().strftime('%Y-%m-%d')
    
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM buses WHERE source=? AND destination=? AND is_tourist_bus=0", (source, destination))
    buses = c.fetchall()
    conn.close()

    bus_list = []
    for bus in buses:
        bus_list.append({
            'id': bus[0],
            'name': bus[1],
            'source': bus[2],
            'destination': bus[3],
            'departure': bus[4],
            'arrival': bus[5],
            'duration': bus[6],
            'price': bus[7],
            'seats': bus[8],
            'type': bus[9],
            'rating': bus[10],
            'amenities': bus[11].split(', ') if bus[11] else []
        })

    return render_template("buses.html", buses=bus_list, source=source, destination=destination, date=date)

@app.route("/tourist_tours")
def tourist_tours():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM buses WHERE is_tourist_bus=1")
    tours = c.fetchall()
    conn.close()
    
    tour_list = []
    for t in tours:
        tour_list.append({
            'id': t[0],
            'name': t[1],
            'city': t[2],
            'tour_name': t[3],
            'departure': t[4],
            'arrival': t[5],
            'duration': t[6],
            'price': t[7],
            'seats': t[8],
            'type': t[9],
            'rating': t[10],
            'amenities': t[11].split(', ') if t[11] else []
        })
    return render_template("tourist.html", tours=tour_list)

@app.route("/book/<int:bus_id>")
def book(bus_id):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM buses WHERE id=?", (bus_id,))
    bus_data = c.fetchone()
    
    if not bus_data:
        conn.close()
        return "Bus or Tour not found", 404

    bus = {
        'id': bus_data[0],
        'name': str(bus_data[1]),
        'source': str(bus_data[2]),
        'destination': str(bus_data[3]),
        'departure': str(bus_data[4]),
        'arrival': str(bus_data[5]),
        'price': int(bus_data[7]),
        'total_seats': int(bus_data[8]),
        'type': str(bus_data[9]),
        'boarding_points': str(bus_data[13]).split(', ') if bus_data[13] else ['Main Stand'],
        'dropping_points': str(bus_data[14]).split(', ') if bus_data[14] else ['Main Stand']
    }

    # Enhanced Seat Logic: separate into lower and upper decks if sleeper
    lower_seats = []
    upper_seats = []
    
    bus_type = str(bus_data[9])
    total_seats = int(bus_data[8])
    bus_name = str(bus_data[1])
    
    is_sleeper = "Sleeper" in bus_type or "Berth" in bus_type or "Double Decker" in bus_type
    
    for i in range(1, total_seats + 1):
        if is_sleeper:
            deck = "Lower" if i <= total_seats // 2 else "Upper"
            # In 2+1 layout (3 seats/row), col index is (i-1) % 3
            # Col 0 and 2 are windows, Col 1 is not
            is_window = (i - 1) % 3 != 1
            seat_type = f"{deck} Berth" if "Sleeper" in bus_type else f"{deck} Deck"
            s_data = {
                'number': i,
                'type': seat_type,
                'is_window': is_window 
            }
            if deck == "Lower": lower_seats.append(s_data)
            else: upper_seats.append(s_data)
        else:
            seat_type = "Standard"
            if "Push-Back" in bus_name or "Premium" in bus_type:
                seat_type = "Push-Back"
            elif "Semi-Sleeper" in bus_type:
                seat_type = "Semi-Sleeper"
            elif i % 4 == 1 or i % 4 == 0:
                seat_type = "Window Seat"
            
            lower_seats.append({
                'number': i,
                'type': seat_type,
                'is_window': "Window" in seat_type
            })
    
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    c.execute("SELECT seat_number FROM bookings WHERE bus_id=? AND travel_date=?", (bus_id, date))
    booked_seats = [row[0] for row in c.fetchall()]
    
    conn.close()
    return render_template("book.html", bus=bus, lower_seats=lower_seats, upper_seats=upper_seats, is_sleeper=is_sleeper, booked_seats=booked_seats, date=date)

@app.route("/payment", methods=["POST"])
def payment():
    bus_id = request.form["bus_id"]
    seat_number = int(request.form["seat_number"])
    seat_type = request.form.get("seat_type", "Standard")
    passenger = request.form["passenger"]
    age = request.form.get("age", 25)
    gender = request.form.get("gender", "Male")
    boarding = request.form.get("boarding", "Main Stand")
    dropping = request.form.get("dropping", "Main Stand")
    travel_date = request.form.get("travel_date")

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT total_seats, price, name, source, destination, departure_time FROM buses WHERE id=?", (bus_id,))
    bus_data = c.fetchone()
    
    if not bus_data:
        conn.close()
        return "Bus not found", 404

    total_seats, price, bus_name, source, destination, dep_time = bus_data

    # Server-side validation to prevent double booking
    if seat_number < 1 or seat_number > total_seats:
        conn.close()
        return f"Error: Seat {seat_number} is out of range. This bus only has {total_seats} seats.", 400

    c.execute("SELECT id FROM bookings WHERE bus_id=? AND seat_number=? AND travel_date=?", (bus_id, seat_number, travel_date))
    if c.fetchone():
        conn.close()
        return f"Error: Seat {seat_number} has just been booked by someone else for {travel_date}. Please choose another seat.", 409

    conn.close()
    session["bus_id"] = bus_id
    session["seat_number"] = seat_number
    session["travel_date"] = travel_date
    session["seat_type"] = seat_type
    session["passenger"] = passenger
    session["age"] = age
    session["gender"] = gender
    session["price"] = price
    session["bus_name"] = bus_name
    session["route"] = f"{source} -> {destination}"
    session["time"] = dep_time
    session["boarding"] = boarding
    session["dropping"] = dropping

    return render_template("payment.html", 
                         passenger=passenger, 
                         seat=seat_number, 
                         seat_type=seat_type,
                         price=price, 
                         bus_name=bus_name,
                         route=session["route"],
                         time=dep_time,
                         boarding=boarding,
                         dropping=dropping)

@app.route("/payment_success", methods=["POST"])
def payment_success():
    if "bus_id" not in session:
        return redirect(url_for('home'))

    bus_id = session["bus_id"]
    seat_number = session["seat_number"]
    seat_type = session.get("seat_type", "Standard")
    passenger = session["passenger"]
    age = session["age"]
    gender = session["gender"]
    travel_date = session["travel_date"]

    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO bookings(bus_id, seat_number, passenger_name, passenger_age, gender, travel_date) VALUES(?,?,?,?,?,?)",
              (bus_id, seat_number, passenger, age, gender, travel_date))
    booking_id = c.lastrowid
    conn.commit()
    conn.close()

    booking_details = {
        'id': booking_id,
        'passenger': passenger,
        'seat': seat_number,
        'seat_type': seat_type,
        'bus_name': session.get('bus_name'),
        'route': session.get('route'),
        'time': session.get('time'),
        'date': session.get('travel_date'),
        'boarding': session.get('boarding'),
        'dropping': session.get('dropping')
    }
    
    return render_template("success.html", details=booking_details)

@app.route("/manage_booking", methods=["GET", "POST"])
def manage_booking():
    booking = None
    all_bookings = []
    error = None
    
    conn = get_db()
    c = conn.cursor()
    
    # Always fetch all bookings to show them together
    c.execute("""
        SELECT b.id, b.passenger_name, b.seat_number, bu.name, bu.source, bu.destination, bu.price, bu.departure_time, b.travel_date
        FROM bookings b
        JOIN buses bu ON b.bus_id = bu.id
        ORDER BY b.id ASC
    """)
    rows = c.fetchall()
    for row in rows:
        all_bookings.append({
            'id': row[0],
            'passenger': row[1],
            'seat': row[2],
            'bus_name': row[3],
            'source': row[4],
            'destination': row[5],
            'price': row[6],
            'time': row[7],
            'date': row[8]
        })
    
    search_query = None
    if request.method == "POST":
        search_query = request.form.get("booking_id", "").strip()
    elif request.args.get("id"):
        search_query = request.args.get("id").strip()

    if search_query:
        # Check if it's a numeric ID (handle optional #)
        booking_id = search_query
        if booking_id.startswith("#"):
            booking_id = booking_id[1:]
            
        if booking_id.isdigit():
            c.execute("""
                SELECT b.id, b.passenger_name, b.seat_number, bu.name, bu.source, bu.destination, bu.price, bu.departure_time, b.travel_date
                FROM bookings b
                JOIN buses bu ON b.bus_id = bu.id
                WHERE b.id = ?
            """, (booking_id,))
        else:
            # Search by passenger name if not a numeric ID
            c.execute("""
                SELECT b.id, b.passenger_name, b.seat_number, bu.name, bu.source, bu.destination, bu.price, bu.departure_time, b.travel_date
                FROM bookings b
                JOIN buses bu ON b.bus_id = bu.id
                WHERE b.passenger_name LIKE ?
                LIMIT 1
            """, (f"%{search_query}%",))
            
        booking_row = c.fetchone()
        if booking_row:
            booking = {
                'id': booking_row[0],
                'passenger': booking_row[1],
                'seat': booking_row[2],
                'bus_name': booking_row[3],
                'source': booking_row[4],
                'destination': booking_row[5],
                'price': booking_row[6],
                'time': booking_row[7],
                'date': booking_row[8]
            }
        else:
            error = f"No booking found for '{search_query}'."
            
    conn.close()
    return render_template("manage.html", booking=booking, all_bookings=all_bookings, error=error)

@app.route("/cancel_booking/<int:booking_id>", methods=["POST"])
def cancel_booking(booking_id):
    conn = get_db()
    c = conn.cursor()
    # Mock Refund Logic
    c.execute("SELECT bu.price FROM bookings b JOIN buses bu ON b.bus_id = bu.id WHERE b.id = ?", (booking_id,))
    row = c.fetchone()
    if row:
        refund_amount = row[0] * 0.8 # 80% refund policy
        
        # 1. Delete the targeted booking
        c.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
        
        # 2. Re-sequence the IDs: Shift all subsequent IDs down by 1
        # This keeps IDs gapless and predictable for the user (1, 2, 3...)
        c.execute("UPDATE bookings SET id = id - 1 WHERE id > ?", (booking_id,))
        
        # 3. Reset the AUTOINCREMENT counter to the current Max ID
        # This ensures the next booking starts from the correct next number (e.g. if 3 was deleted, next is 3)
        c.execute("SELECT MAX(id) FROM bookings")
        max_id_row = c.fetchone()
        max_id = max_id_row[0] if max_id_row and max_id_row[0] is not None else 0
        
        # Update sqlite_sequence to ensure next booking takes the next available ID
        c.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'bookings'", (max_id,))
        
        conn.commit()
        conn.close()
        return render_template("cancel_success.html", refund=int(refund_amount), booking_id=booking_id)
    
    conn.close()
    return "Error: Booking not found for cancellation."

@app.route("/track/<int:bus_id>")
def track(bus_id):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT name, source, destination, departure_time FROM buses WHERE id=?", (bus_id,))
    bus = c.fetchone()
    conn.close()
    
    if not bus:
        return "Bus tracking information not available."
    
    return render_template("track.html", bus_name=bus[0], source=bus[1], destination=bus[2])

if __name__ == "__main__":
    app.run(debug=True)
