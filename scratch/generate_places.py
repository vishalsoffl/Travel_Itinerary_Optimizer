import pandas as pd
import random

CITIES = {
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Chennai": (13.0827, 80.2707),
    "Bangalore": (12.9716, 77.5946),
    "Kolkata": (22.5726, 88.3639),
    "Jaipur": (26.9124, 75.7873),
    "Agra": (27.1767, 78.0081),
    "Hyderabad": (17.3850, 78.4867),
    "Pune": (18.5204, 73.8567),
    "Goa": (15.2993, 74.1240),
    "Kochi": (9.9312, 76.2673),
    "Varanasi": (25.3176, 82.9739)
}

CATEGORIES = ["history", "nature", "spiritual", "shopping", "food", "amusement", "adventure", "entertainment", "leisure"]

# Generic pools
POOL = {
    "history": ["Fort", "Palace", "Museum", "Tomb", "Monument", "Ruins", "Gateway", "Memorial", "Estate", "Heritage Village", "Caves"],
    "nature": ["Lake", "Botanical Garden", "National Park", "Hill", "Valley", "Waterfall", "Beach", "Forest Reserve", "Sunset Point", "Bird Sanctuary"],
    "spiritual": ["Temple", "Mosque", "Church", "Gurudwara", "Ashram", "Shrine", "Math", "Pagoda"],
    "shopping": ["Bazaar", "Market", "Mall", "Street", "Chowk", "Plaza", "Arcade", "Haat", "Flea Market", "Boutique Alley"],
    "food": ["Food Street", "Cafe", "Bistro", "Dhaba", "Restaurant", "Eatery", "Food Court", "Bakery", "Brewery"],
    "amusement": ["Theme Park", "Water Park", "Fun City", "Wonderland", "Snow World"],
    "adventure": ["Trekking Trail", "Scuba Diving Club", "Paragliding Spot", "Go-Karting Track", "Zip Line", "Safari", "Camp", "Bungee Jump"],
    "entertainment": ["Playzone", "Gaming Arcade", "VR Arena", "Go-Karting", "Bowling Alley", "Laser Tag", "Mystery Escape Room", "Trampoline Park"],
    "leisure": ["City Park", "Promenade", "Marina", "Hangout Cafe", "Rooftop Lounge", "Drive-in Cinema", "Cultural Center"]
}

DESCRIPTIONS = {
    "history": "A magnificent historical landmark that offers a deep dive into the region's rich past.",
    "nature": "Escape the hustle and bustle at this beautiful natural retreat perfect for relaxation.",
    "spiritual": "Find peace and tranquility at this revered spiritual site known for its serene atmosphere.",
    "shopping": "Shop till you drop at this vibrant area offering a variety of local goods and souvenirs.",
    "food": "Indulge in mouth-watering local delicacies at this must-visit destination for any food lover.",
    "amusement": "Experience thrills and non-stop fun at this highly-rated amusement and entertainment park.",
    "adventure": "Get your adrenaline pumping with exciting activities and breathtaking outdoor adventures.",
    "entertainment": "Dive into fun with games, VR, go-karts, and high-energy indoor activities perfect for friends and family.",
    "leisure": "A perfect spot to chill, relax, and enjoy the local vibe at your own pace."
}

# Specific famous places to inject
SPECIFICS = [
    {"name": "Wonderla Amusement Park", "city": "Bangalore", "category": "amusement", "lat": 12.8343, "lon": 77.4010, "cost": 1500, "rating": 4.8},
    {"name": "Wonderla Amusement Park", "city": "Kochi", "category": "amusement", "lat": 10.0381, "lon": 76.3533, "cost": 1200, "rating": 4.7},
    {"name": "Wonderla Amusement Park", "city": "Hyderabad", "category": "amusement", "lat": 17.2078, "lon": 78.4719, "cost": 1400, "rating": 4.6},
    {"name": "MGM Dizzee World", "city": "Chennai", "category": "amusement", "lat": 12.8228, "lon": 80.2443, "cost": 1000, "rating": 4.4},
    {"name": "Queensland Amusement Park", "city": "Chennai", "category": "amusement", "lat": 13.0232, "lon": 80.0152, "cost": 800, "rating": 4.3},
    {"name": "EsselWorld", "city": "Mumbai", "category": "amusement", "lat": 19.2312, "lon": 72.8058, "cost": 1300, "rating": 4.5},
    {"name": "Imagicaa", "city": "Pune", "category": "amusement", "lat": 18.8252, "lon": 73.2755, "cost": 2500, "rating": 4.8},
    {"name": "VGP Universal Kingdom", "city": "Chennai", "category": "amusement", "lat": 12.9056, "lon": 80.2520, "cost": 900, "rating": 4.2},
    {"name": "Snow World", "city": "Hyderabad", "category": "amusement", "lat": 17.4150, "lon": 78.4842, "cost": 600, "rating": 4.3},
    {"name": "Nicco Park", "city": "Kolkata", "category": "amusement", "lat": 22.5714, "lon": 88.4239, "cost": 750, "rating": 4.4},
    {"name": "Smaaash Playzone", "city": "Mumbai", "category": "entertainment", "lat": 19.0069, "lon": 72.8290, "cost": 2000, "rating": 4.6},
    {"name": "Smaaash Playzone", "city": "Delhi", "category": "entertainment", "lat": 28.5355, "lon": 77.1554, "cost": 2000, "rating": 4.5},
    {"name": "Kart Attack Go-Karting", "city": "Chennai", "category": "entertainment", "lat": 12.8943, "lon": 80.2263, "cost": 500, "rating": 4.4},
    {"name": "Torq03 Go-Karting", "city": "Bangalore", "category": "entertainment", "lat": 12.9663, "lon": 77.7126, "cost": 800, "rating": 4.5},
    {"name": "Phoenix Marketcity", "city": "Mumbai", "category": "shopping", "lat": 19.0866, "lon": 72.8885, "cost": 3000, "rating": 4.6},
    {"name": "Phoenix Marketcity", "city": "Chennai", "category": "shopping", "lat": 12.9918, "lon": 80.2166, "cost": 2500, "rating": 4.7},
    {"name": "Select Citywalk Mall", "city": "Delhi", "category": "shopping", "lat": 28.5285, "lon": 77.2188, "cost": 4000, "rating": 4.8},
    {"name": "Lulu Mall", "city": "Kochi", "category": "shopping", "lat": 10.0274, "lon": 76.3080, "cost": 2000, "rating": 4.8},
    {"name": "Marine Drive Promenade", "city": "Mumbai", "category": "leisure", "lat": 18.9439, "lon": 72.8231, "cost": 0, "rating": 4.9},
    {"name": "Cubbon Park", "city": "Bangalore", "category": "leisure", "lat": 12.9779, "lon": 77.5952, "cost": 0, "rating": 4.7},
    {"name": "Taj Mahal", "city": "Agra", "category": "history", "lat": 27.1751, "lon": 78.0421, "cost": 50, "rating": 5.0},
    {"name": "Red Fort", "city": "Delhi", "category": "history", "lat": 28.6562, "lon": 77.2410, "cost": 50, "rating": 4.7},
    {"name": "Gateway of India", "city": "Mumbai", "category": "history", "lat": 18.9220, "lon": 72.8347, "cost": 0, "rating": 4.6},
]

places = []
p_id = 1

# Add specific places first
for sp in SPECIFICS:
    places.append({
        "id": p_id,
        "name": sp["name"],
        "city": sp["city"],
        "category": sp["category"],
        "latitude": sp["lat"],
        "longitude": sp["lon"],
        "avg_time_hours": 3.0 if sp["category"] in ["amusement", "shopping", "entertainment"] else 1.5,
        "cost": sp["cost"],
        "rating": sp["rating"],
        "description": DESCRIPTIONS[sp["category"]]
    })
    p_id += 1

# Add generic places to pad the dataset massively
for city, (base_lat, base_lon) in CITIES.items():
    for category in CATEGORIES:
        # Generate 4-6 places per category per city to make it massive
        num_places = random.randint(4, 6)
        for _ in range(num_places):
            suffix = random.choice(POOL[category])
            name = f"{city} {category.capitalize()} {suffix}"
            
            # Slightly randomize lat/lon around the base
            lat = base_lat + random.uniform(-0.15, 0.15)
            lon = base_lon + random.uniform(-0.15, 0.15)
            
            # Cost distribution
            if category in ['amusement', 'adventure', 'entertainment']:
                cost = random.randint(500, 3000)
            elif category in ['history', 'nature', 'spiritual', 'leisure']:
                cost = random.randint(0, 300)
            elif category == 'shopping':
                cost = random.randint(500, 8000)
            elif category == 'food':
                cost = random.randint(200, 2500)
                
            avg_time = random.choice([1.0, 1.5, 2.0, 3.0, 4.0, 5.0])
            if category in ['amusement', 'adventure', 'nature', 'shopping', 'entertainment']:
                avg_time += 2.0
                
            rating = round(random.uniform(3.8, 5.0), 1)
            
            places.append({
                "id": p_id,
                "name": name,
                "city": city,
                "category": category,
                "latitude": round(lat, 5),
                "longitude": round(lon, 5),
                "avg_time_hours": avg_time,
                "cost": cost,
                "rating": rating,
                "description": DESCRIPTIONS[category]
            })
            p_id += 1

df = pd.DataFrame(places)
df.drop_duplicates(subset=['name', 'city'], inplace=True) # remove dupes with same name in same city
df.to_csv('dataset/places_india.csv', index=False)
print(f"Successfully generated {len(df)} places across {len(CITIES)} cities.")
