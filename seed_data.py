import random
from datetime import datetime, timedelta
from faker import Faker
from sqlalchemy import create_engine, text

DB_URL = "postgresql://postgres:admin@localhost:5432/warehouse_inventory"

fake = Faker()
engine = create_engine(DB_URL)

def generate_suppliers(n=10):
    print(f"--- Generating {n} Suppliers ---")
    data = []
    for _ in range(n):
        data.append({
            "name": fake.company(),
            "country": fake.country(),
            "contract_start_date": fake.date_between(start_date='-5y', end_date='today'),
            "reliability_score": round(random.uniform(2.5, 5.0), 2)
        })
    
    with engine.connect() as conn:
        conn.execute(
            text("INSERT INTO suppliers (name, country, contract_start_date, reliability_score) VALUES (:name, :country, :contract_start_date, :reliability_score)"),
            data
        )
        conn.commit()

def generate_warehouses(n=5):
    print(f"--- Generating {n} Warehouses ---")
    data = []
    for _ in range(n):
        data.append({
            "city": fake.city(),
            "state": fake.state(),
            "total_capacity_sqft": random.randint(10000, 100000)
        })
    
    with engine.connect() as conn:
        conn.execute(
            text("INSERT INTO warehouses (city, state, total_capacity_sqft) VALUES (:city, :state, :total_capacity_sqft)"),
            data
        )
        conn.commit()

def generate_products(n=30):
    print(f"--- Generating {n} Products ---")
    # Fetch supplier IDs to link them
    with engine.connect() as conn:
        supplier_ids = [row[0] for row in conn.execute(text("SELECT supplier_id FROM suppliers")).fetchall()]
    
    categories = ['Electronics', 'Furniture', 'Clothing', 'Auto Parts', 'Perishables']
    
    data = []
    for _ in range(n):
        data.append({
            "name": fake.word().capitalize() + " " + fake.word().capitalize(),
            "category": random.choice(categories),
            "unit_price": round(random.uniform(10.0, 500.0), 2),
            "supplier_id": random.choice(supplier_ids),
            "unit_weight_kg": round(random.uniform(0.5, 50.0), 2)
        })
        
    with engine.connect() as conn:
        conn.execute(
            text("INSERT INTO products (name, category, unit_price, supplier_id, unit_weight_kg) VALUES (:name, :category, :unit_price, :supplier_id, :unit_weight_kg)"),
            data
        )
        conn.commit()

def generate_inventory():
    print("--- Generating Inventory Snapshots ---")
    with engine.connect() as conn:
        wh_ids = [row[0] for row in conn.execute(text("SELECT warehouse_id FROM warehouses")).fetchall()]
        prod_ids = [row[0] for row in conn.execute(text("SELECT product_id FROM products")).fetchall()]
        
        data = []
        # Populate random products in random warehouses
        for wh in wh_ids:
            # Pick a random subset of products for this warehouse
            selected_products = random.sample(prod_ids, k=random.randint(5, 15))
            for prod in selected_products:
                data.append({
                    "warehouse_id": wh,
                    "product_id": prod,
                    "quantity_on_hand": random.randint(0, 500),
                    "minimum_stock_level": random.randint(10, 50)
                })
        
        conn.execute(
            text("INSERT INTO inventory_snapshot (warehouse_id, product_id, quantity_on_hand, minimum_stock_level) VALUES (:warehouse_id, :product_id, :quantity_on_hand, :minimum_stock_level)"),
            data
        )
        conn.commit()

def generate_shipments(n=100):
    print(f"--- Generating {n} Shipment Records (Creating the MESS) ---")
    with engine.connect() as conn:
        prod_ids = [row[0] for row in conn.execute(text("SELECT product_id FROM products")).fetchall()]
        wh_ids = [row[0] for row in conn.execute(text("SELECT warehouse_id FROM warehouses")).fetchall()]
        
    data = []
    for _ in range(n):
        # Logic: 
        # 1. Pick a start date in the last year
        # 2. Schedule arrival 5-10 days later
        # 3. MESSY DATA: 20% chance it arrives late
        
        start_date = fake.date_between(start_date='-1y', end_date='today')
        scheduled = start_date + timedelta(days=random.randint(5, 15))
        
        # Decide Fate of Shipment
        fate = random.random()
        status = 'Delivered'
        actual = scheduled
        
        if fate < 0.15: # 15% Late
            actual = scheduled + timedelta(days=random.randint(1, 10))
            status = 'Delayed'
        elif fate < 0.20: # 5% Lost
            actual = None
            status = 'Lost'
        elif fate < 0.25: # 5% Still in transit
            actual = None
            status = 'In-Transit'
            
        data.append({
            "product_id": random.choice(prod_ids),
            "origin_warehouse_id": random.choice(wh_ids),
            "destination_warehouse_id": random.choice(wh_ids), # Simplified: ignoring same origin/dest logic for now
            "scheduled_arrival": scheduled,
            "actual_arrival": actual,
            "quantity": random.randint(10, 1000),
            "status": status
        })
        
    with engine.connect() as conn:
        conn.execute(
            text("INSERT INTO shipments (product_id, origin_warehouse_id, destination_warehouse_id, scheduled_arrival, actual_arrival, quantity, status) VALUES (:product_id, :origin_warehouse_id, :destination_warehouse_id, :scheduled_arrival, :actual_arrival, :quantity, :status)"),
            data
        )
        conn.commit()

if __name__ == "__main__":
    print("Initializing Data Feed...")
    try:
        generate_suppliers(20)
        generate_warehouses(8)
        generate_products(50)
        generate_inventory()
        generate_shipments(200) # 200 Historical records
        print("\nSUCCESS: Database seeded with messy, realistic data.")
    except Exception as e:
        print(f"\nERROR: {e}")