import sqlite3
import random
import os
import pandas as pd
import numpy as np

DB_PATH = "estateai.db"

# Realistic Unsplash Image Arrays (3 photos each)
# Format: List of lists, where each sublist represents a property's photos
LUXURY_IMAGES = [
    ["https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?w=800", "https://images.unsplash.com/photo-1600607687931-cebf0746e426?w=800", "https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?w=800"],
    ["https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=800", "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=800", "https://images.unsplash.com/photo-1600566752355-35792bedcfea?w=800"],
    ["https://images.unsplash.com/photo-1600585154340-be6161a56a0c?w=800", "https://images.unsplash.com/photo-1600585154526-990dced4ea0d?w=800", "https://images.unsplash.com/photo-1600566753086-00f18efc2297?w=800"]
]

COMFORTABLE_IMAGES = [
    ["https://images.unsplash.com/photo-1580587771525-78b9dba3b914?w=800", "https://images.unsplash.com/photo-1583847268964-b28dc8f51f92?w=800", "https://images.unsplash.com/photo-1505691938895-1758d7def515?w=800"],
    ["https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800", "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800", "https://images.unsplash.com/photo-1484154218962-a197022b5858?w=800"],
    ["https://images.unsplash.com/photo-1570129477492-45c003edd2be?w=800", "https://images.unsplash.com/photo-1502005229762-cf1b2da7c5d6?w=800", "https://images.unsplash.com/photo-1505693314120-0d443867891c?w=800"]
]

VALUE_IMAGES = [
    ["https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800", "https://images.unsplash.com/photo-1502672260266-1c1c24240f38?w=800", "https://images.unsplash.com/photo-1560185007-cde436f6a4d0?w=800"],
    ["https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=800", "https://images.unsplash.com/photo-1484154218962-a197022b5858?w=800", "https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?w=800"],
    ["https://images.unsplash.com/photo-1502672023488-70e25813eb80?w=800", "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800", "https://images.unsplash.com/photo-1560185009-ddbcb97e57c6?w=800"]
]

# Real micro-locations for other cities
OTHER_CITIES = {
    "Mysuru": {"price_sqft": 6500, "localities": ["Gokulam", "Jayalakshmipuram", "Saraswathipuram", "Kuvempunagar", "Vijayanagar"]},
    "Hubballi": {"price_sqft": 6400, "localities": ["Vidya Nagar", "Shirur Park", "Navanagar", "Gokul Road", "Deshpande Nagar"]},
    "Mangaluru": {"price_sqft": 5500, "localities": ["Kadri", "Bejai", "Kankanady", "Urwa", "Surathkal"]},
    "Belagavi": {"price_sqft": 5300, "localities": ["Tilakwadi", "Camp", "Bhagya Nagar", "Hindwadi", "Shahapur"]}
}

AMENITIES_POOL = ["Pool", "Gym", "Garden", "Security", "Parking", "Clubhouse", "Balcony", "Power Backup"]

def generate_mock_data():
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except:
            pass # Ignore lock errors if Flask is running, sqlite handles writes anyway, but dropping table is safer
            
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS properties")
    cursor.execute("""
        CREATE TABLE properties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_type TEXT,
            category TEXT,
            name TEXT,
            price INTEGER,
            location TEXT,
            beds INTEGER,
            baths REAL,
            sqft INTEGER,
            type TEXT,
            amenities TEXT,
            description TEXT,
            image_url TEXT
        )
    """)

    props_to_insert = []

    # --- 1. REAL DATA FROM BENGALURU CSV ---
    try:
        df = pd.read_csv("Bengaluru_House_Data.csv")
        # Clean data roughly
        df = df.dropna(subset=['location', 'size', 'total_sqft', 'bath', 'price'])
        
        # Take 100 random rows
        df_sample = df.sample(n=100, random_state=42)
        
        for _, row in df_sample.iterrows():
            loc = str(row['location']).strip()
            # Try to get beds from size (e.g. '2 BHK')
            try:
                beds = int(str(row['size']).split()[0])
            except:
                beds = 2
                
            baths = float(row['bath'])
            
            # Extract sqft
            try:
                sqft = float(str(row['total_sqft']).split('-')[0].strip())
            except:
                sqft = 1200.0
                
            price_lakhs = float(row['price'])
            actual_price = int(price_lakhs * 100000)
            
            # Determine category based on price
            if actual_price > 20000000:
                category = "luxurious"
                images = random.choice(LUXURY_IMAGES)
                prop_type = random.choice(["Villa", "Penthouse"])
            elif actual_price > 7500000:
                category = "comfortable"
                images = random.choice(COMFORTABLE_IMAGES)
                prop_type = random.choice(["Apartment", "House"])
            else:
                category = "value"
                images = random.choice(VALUE_IMAGES)
                prop_type = "Apartment"

            listing_type = random.choice(["Buy", "Buy", "Buy", "Rent"])
            if listing_type == "Rent":
                # Calculate rent
                actual_price = int((actual_price * 0.035) / 12)
                actual_price = round(actual_price / 1000) * 1000
                
            image_urls = ",".join(images)
            amenities = ",".join(random.sample(AMENITIES_POOL, random.randint(3, 6)))
            desc = f"A stunning {category} {prop_type.lower()} in {loc}, Bengaluru. {beds} BHK layout with {baths} baths. Very close to key amenities."
            name = f"{beds} BHK {prop_type} in {loc}"
            
            props_to_insert.append((listing_type, category, name, actual_price, "Bengaluru", beds, baths, int(sqft), prop_type, amenities, desc, image_urls))
    except Exception as e:
        print(f"Error loading CSV: {e}")

    # --- 2. SYNTHESIZED DATA FOR OTHER CITIES ---
    for city, data in OTHER_CITIES.items():
        for _ in range(25): # 25 properties per city
            locality = random.choice(data["localities"])
            category = random.choice(["luxurious", "comfortable", "value"])
            
            if category == "luxurious":
                sqft = random.randint(3000, 6000)
                multiplier = 1.5
                images = random.choice(LUXURY_IMAGES)
                prop_type = "Villa"
                beds = random.randint(4, 6)
            elif category == "comfortable":
                sqft = random.randint(1500, 2500)
                multiplier = 1.0
                images = random.choice(COMFORTABLE_IMAGES)
                prop_type = "Apartment"
                beds = random.randint(2, 3)
            else:
                sqft = random.randint(800, 1200)
                multiplier = 0.7
                images = random.choice(VALUE_IMAGES)
                prop_type = "Apartment"
                beds = random.randint(1, 2)
                
            base_price = sqft * data["price_sqft"] * multiplier
            actual_price = int(base_price * random.uniform(0.9, 1.1))
            
            listing_type = random.choice(["Buy", "Buy", "Buy", "Rent"])
            if listing_type == "Rent":
                actual_price = int((actual_price * 0.035) / 12)
                actual_price = round(actual_price / 1000) * 1000
            else:
                actual_price = round(actual_price / 50000) * 50000
                
            baths = beds + random.choice([0, 1])
            image_urls = ",".join(images)
            amenities = ",".join(random.sample(AMENITIES_POOL, random.randint(2, 6)))
            name = f"{beds} BHK {prop_type} in {locality}"
            desc = f"Beautiful {prop_type.lower()} in the prime area of {locality}, {city}. Perfect for a {category} lifestyle."
            
            props_to_insert.append((listing_type, category, name, actual_price, city, beds, baths, sqft, prop_type, amenities, desc, image_urls))

    # Insert all
    cursor.executemany("""
        INSERT INTO properties (listing_type, category, name, price, location, beds, baths, sqft, type, amenities, description, image_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, props_to_insert)

    conn.commit()
    conn.close()
    print(f"Database populated with {len(props_to_insert)} real and realistic properties.")

if __name__ == "__main__":
    generate_mock_data()
