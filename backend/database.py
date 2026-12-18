import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "tripora.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS destinations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        tagline TEXT,
        category TEXT,
        description TEXT,
        best_time TEXT,
        local_food TEXT,
        attractions TEXT,
        tips TEXT,
        image_url TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS packages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT,
        duration TEXT,
        price_inr INTEGER,
        old_price_inr INTEGER,
        discount_label TEXT,
        highlights TEXT,
        includes_hotel INTEGER DEFAULT 1,
        includes_meals INTEGER DEFAULT 1,
        includes_transfers INTEGER DEFAULT 1,
        includes_guide INTEGER DEFAULT 1,
        image_url TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS hotels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        destination TEXT,
        location TEXT,
        room_type TEXT,
        facilities TEXT,
        rating REAL,
        price_per_night_inr INTEGER,
        image_url TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_reference TEXT UNIQUE NOT NULL,
        item_name TEXT NOT NULL,
        travel_dates TEXT NOT NULL,
        lead_name TEXT NOT NULL,
        contact_info TEXT NOT NULL,
        travelers INTEGER NOT NULL,
        special_requests TEXT,
        total_inr INTEGER NOT NULL,
        status TEXT DEFAULT 'Request Recorded',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS contact_enquiries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        message TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    if cur.execute("SELECT COUNT(*) FROM destinations").fetchone()[0] == 0:
        cur.executemany(
            """INSERT INTO destinations (name, tagline, category, description, best_time, local_food, attractions, tips, image_url)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                ("Maldives", "Paradise on Earth", "International", "Crystal-clear lagoons, overwater villas, and coral reefs perfect for couples and families.", "Nov – Apr", "Mas Huni, Garudhiya", "South Ari Atoll, Male, Banana Reef", "Carry reef-safe sunscreen and book speedboat transfers early.", "/assets/destinations/maldives.jpg"),
                ("Thailand", "Emerald Islands", "International", "Limestone cliffs, vibrant night markets, and tropical islands.", "Nov – Mar", "Pad Thai, Mango Sticky Rice", "Phi Phi Islands, Krabi, Bangkok Grand Palace", "Dress modestly at temples and use local ferry passes.", "/assets/destinations/thailand.jpg"),
                ("Greece", "Aegean Dream", "International", "Whitewashed cliffside villages in Santorini with golden sunsets.", "May – Oct", "Moussaka, Souvlaki, Baklava", "Oia, Fira, Red Beach, Acropolis", "Stay near Oia caldera for sunrise views without crowds.", "/assets/destinations/greece.jpg"),
                ("Switzerland", "Alpine Scenic Rails", "International", "Snow-capped peaks, serene lakes, and panoramic mountain trains.", "Jun – Sep / Dec – Feb", "Cheese Fondue, Rosti", "Zermatt, Interlaken, Lake Lucerne", "Get a Swiss Travel Pass for unlimited scenic trains.", "/assets/destinations/switzerland.jpg"),
                ("Bali", "Island of Temples", "International", "Lush rice terraces, coastal temples, and relaxing beach clubs.", "Apr – Oct", "Nasi Goreng, Satay", "Uluwatu, Ubud Rice Terraces, Tanah Lot", "Rent a private driver for day-long temple hopping.", "/assets/destinations/bali.jpg"),
            ],
        )

    if cur.execute("SELECT COUNT(*) FROM packages").fetchone()[0] == 0:
        cur.executemany(
            """INSERT INTO packages (title, category, duration, price_inr, old_price_inr, discount_label, highlights, includes_hotel, includes_meals, includes_transfers, includes_guide, image_url)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                ("Andaman Island Escape", "Family", "5 Days / 4 Nights", 28500, 35600, "20% OFF", "Havelock Reef, Cruise Ferry, Radhanagar Beach", 1, 1, 1, 1, "/assets/pakacges/andaman.jpg"),
                ("Goa Coastal Retreat", "Budget", "4 Days / 3 Nights", 16500, 19500, "15% OFF", "Beachfront Stay, North & South Goa Tour, Sunset Cruise", 1, 1, 1, 0, "/assets/pakacges/goa.jpg"),
                ("Himachal Alpine Trail", "Adventure", "6 Days / 5 Nights", 24900, 30400, "18% OFF", "Manali & Kasol, Guided Pine Valley Trek, Campfire", 1, 1, 1, 1, "/assets/pakacges/himachal.jpg"),
            ],
        )

    if cur.execute("SELECT COUNT(*) FROM hotels").fetchone()[0] == 0:
        cur.executemany(
            """INSERT INTO hotels (name, destination, location, room_type, facilities, rating, price_per_night_inr, image_url)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                ("Coral Cove Villas", "Maldives", "South Ari Atoll, Maldives", "Overwater Pool Villa", "Infinity Pool, Breakfast, Reef Snorkeling, Wi-Fi", 4.9, 18500, "/assets/hotels/cora.jpg"),
                ("Alpine Crest Chalet", "Switzerland", "Zermatt, Switzerland", "Panoramic Mountain Suite", "Heated Spa, Fireplace, Mountain View, Breakfast", 4.8, 21000, "/assets/hotels/alpine.jpg"),
                ("Aegean Courtyard Riad", "Greece", "Oia, Santorini", "Cliffside Plunge Suite", "Private Plunge Pool, Sunset Deck, Airport Pickup", 4.9, 19800, "/assets/hotels/Aangan2.webp"),
            ],
        )

    conn.commit()
    conn.close()
