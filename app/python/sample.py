"""The sample basket. These prices, fees and warehouse cities are made up for the demonstration.

They are not current prices from the shops. Replace them on the page with the prices you see.
"""

SHOPS = {
    "amazon": {"name": "Amazon", "fee": 40, "free_from": 499, "city": "Mumbai", "lat": 19.08, "lon": 72.88},
    "flipkart": {"name": "Flipkart", "fee": 50, "free_from": 500, "city": "Bengaluru", "lat": 12.97, "lon": 77.59},
    "meesho": {"name": "Meesho", "fee": 25, "free_from": 300, "city": "Jaipur", "lat": 26.91, "lon": 75.79},
    "snapdeal": {"name": "Snapdeal", "fee": 49, "free_from": 599, "city": "New Delhi", "lat": 28.61, "lon": 77.21},
    "myntra": {"name": "Myntra", "fee": 79, "free_from": 999, "city": "Hyderabad", "lat": 17.38, "lon": 78.49},
}

BASKET = [
    {"name": "Electric kettle", "want": 5, "prices": {"amazon": 699, "flipkart": 679, "snapdeal": 720}},
    {"name": "Cotton bedsheet", "want": 4, "prices": {"amazon": 449, "flipkart": 465, "meesho": 389, "snapdeal": 420, "myntra": 599}},
    {"name": "Extension board", "want": 5, "prices": {"amazon": 349, "flipkart": 329, "snapdeal": 345}},
    {"name": "Study lamp", "want": 4, "prices": {"amazon": 399, "flipkart": 425, "meesho": 375, "snapdeal": 410}},
    {"name": "Notebooks, pack of 6", "want": 3, "prices": {"amazon": 240, "flipkart": 235, "meesho": 229, "snapdeal": 219}},
    {"name": "Wired earphones", "want": 2, "prices": {"amazon": 299, "flipkart": 289, "meesho": 285, "snapdeal": 280, "myntra": 349}},
    {"name": "Plain T-shirt", "want": 2, "prices": {"amazon": 329, "flipkart": 319, "meesho": 310, "snapdeal": 315, "myntra": 299}},
    {"name": "Steel water bottle", "want": 3, "prices": {"amazon": 379, "flipkart": 385, "meesho": 399, "snapdeal": 369}},
]
