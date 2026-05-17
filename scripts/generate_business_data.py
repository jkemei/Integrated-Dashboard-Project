#!/usr/bin/env python3
import csv
import datetime

products = [
    "AlphaPhone X",
    "AlphaPad Pro",
    "Cable Plus",
    "Wireless Charger",
    "SmartWatch S",
    "Laptop L15",
    "Desk Lamp",
    "Office Chair",
    "Cloud Storage 1TB",
    "Analytics Pro",
]

price_map = {
    "AlphaPhone X": 799.00,
    "AlphaPad Pro": 999.00,
    "Cable Plus": 19.99,
    "Wireless Charger": 39.99,
    "SmartWatch S": 249.00,
    "Laptop L15": 1199.00,
    "Desk Lamp": 49.99,
    "Office Chair": 199.00,
    "Cloud Storage 1TB": 99.00,
    "Analytics Pro": 9999.00,
}

department_map = {
    "AlphaPhone X": "Electronics",
    "AlphaPad Pro": "Electronics",
    "Cable Plus": "Accessories",
    "Wireless Charger": "Accessories",
    "SmartWatch S": "Wearables",
    "Laptop L15": "Computers",
    "Desk Lamp": "Home",
    "Office Chair": "Furniture",
    "Cloud Storage 1TB": "Services",
    "Analytics Pro": "Software",
}

regions = ["North", "South", "East", "West", "Central"]
customer_types = ["Consumer", "Small Business", "Enterprise"]

OUT = "data/business_data.csv"
NUM_ROWS = 1000

with open(OUT, "w", newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(["transaction_id", "date", "product", "department", "revenue", "quantity", "region", "customer_type"])

    for i in range(1, NUM_ROWS + 1):
        transaction_id = f"T{i:07d}"
        # cycle months across 2023-2024 (24 months)
        month_index = (i - 1) % 24
        year = 2023 + (month_index // 12)
        month = (month_index % 12) + 1
        day = ((i * 7) % 28) + 1  # keep valid days 1-28
        date = datetime.date(year, month, day).isoformat()

        product = products[(i - 1) % len(products)]
        department = department_map[product]

        quantity = ((i * 13) % 20) + 1
        # small deterministic variability factor between ~0.85 and ~1.15
        factor = 0.85 + ((i * 11) % 31) / 100.0
        price = price_map[product]
        revenue = round(price * quantity * factor, 2)

        region = regions[(i - 1) % len(regions)]
        customer_type = customer_types[((i * 5) % 3)]

        writer.writerow([transaction_id, date, product, department, f"{revenue:.2f}", quantity, region, customer_type])

print(f"Wrote {NUM_ROWS} rows to {OUT}")
