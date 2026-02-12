from logic import database
import sqlite3
import os

# Create images directory if not exists
if not os.path.exists("images"):
    os.makedirs("images")

def create_dummy_image(name):
    path = f"images/{name}.png"
    with open(path, "w") as f:
        f.write("Dummy Image Content")
    return path

def seed():
    print("Seeding database with enhanced product catalog...")
    
    # 1. Clear existing data
    conn = database.get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM products")
    cur.execute("DELETE FROM inventory")
    conn.commit()
    conn.close()
    
    # 2. Add Products (20+ items across categories)
    products = [
        # Electronics
        ("Dell XPS 15 Laptop", "Electronics", "Dell", 1499.99, create_dummy_image("dell_xps")),
        ("MacBook Pro 14", "Electronics", "Apple", 1999.99, create_dummy_image("macbook")),
        ("HP Pavilion Gaming", "Electronics", "HP", 899.99, create_dummy_image("hp_gaming")),
        ("iPhone 15 Pro", "Electronics", "Apple", 999.99, create_dummy_image("iphone15")),
        ("Samsung Galaxy S24", "Electronics", "Samsung", 849.99, create_dummy_image("galaxy_s24")),
        ("iPad Air", "Electronics", "Apple", 599.99, create_dummy_image("ipad_air")),
        ("Samsung Tab S9", "Electronics", "Samsung", 549.99, create_dummy_image("tab_s9")),
        
        # Accessories
        ("Logitech MX Master 3", "Accessories", "Logitech", 99.99, create_dummy_image("mx_master")),
        ("Razer DeathAdder V3", "Accessories", "Razer", 69.99, create_dummy_image("deathadder")),
        ("Corsair K95 RGB", "Accessories", "Corsair", 199.99, create_dummy_image("k95")),
        ("Keychron K2", "Accessories", "Keychron", 89.99, create_dummy_image("keychron")),
        ("Sony WH-1000XM5", "Audio", "Sony", 399.99, create_dummy_image("sony_xm5")),
        ("AirPods Pro 2", "Audio", "Apple", 249.99, create_dummy_image("airpods_pro")),
        ("Anker PowerCore 20K", "Accessories", "Anker", 49.99, create_dummy_image("powercore")),
        ("USB-C Hub 7-in-1", "Accessories", "Anker", 39.99, create_dummy_image("usb_hub")),
        
        # Gaming
        ("PlayStation 5", "Gaming", "Sony", 499.99, create_dummy_image("ps5")),
        ("Xbox Series X", "Gaming", "Microsoft", 499.99, create_dummy_image("xbox_x")),
        ("Nintendo Switch OLED", "Gaming", "Nintendo", 349.99, create_dummy_image("switch_oled")),
        ("DualSense Controller", "Gaming", "Sony", 69.99, create_dummy_image("dualsense")),
        ("Xbox Elite Controller", "Gaming", "Microsoft", 179.99, create_dummy_image("elite_controller")),
        
        # Home Appliances
        ("Ninja Blender Pro", "Appliances", "Ninja", 129.99, create_dummy_image("ninja_blender")),
        ("Instant Pot Duo", "Appliances", "Instant Pot", 89.99, create_dummy_image("instant_pot")),
        ("Dyson V15 Vacuum", "Appliances", "Dyson", 649.99, create_dummy_image("dyson_v15")),
    ]
    
    for p in products:
        database.insert_product(*p)
        print(f"✓ Added: {p[0]}")
    
    # 3. Add Inventory with varied distribution
    # Fetch all products
    db_products = database.fetch_products()
    
    # Get stores
    stores = database.fetch_stores()  # [(id, name, city), ...]
    
    conn = database.get_connection()
    cur = conn.cursor()
    
    # Strategy: Not all products in all stores, varied quantities
    import random
    
    for prod in db_products:
        pid = prod[0]
        product_name = prod[1]
        
        # Randomly decide which stores get this product (70% chance per store)
        for store in stores:
            store_id = store[0]
            store_name = store[1]
            
            if random.random() < 0.7:  # 70% chance this store has this product
                # Varied quantities
                if "Laptop" in product_name or "MacBook" in product_name:
                    qty = random.randint(3, 15)  # Lower stock for expensive items
                elif "Gaming" in product_name or "PlayStation" in product_name or "Xbox" in product_name:
                    qty = random.randint(5, 20)
                else:
                    qty = random.randint(10, 50)  # Higher stock for accessories
                
                cur.execute("INSERT INTO inventory (product_id, store_id, quantity) VALUES (?, ?, ?)", 
                           (pid, store_id, qty))
                print(f"  → {store_name}: {qty} units")
    
    conn.commit()
    conn.close()
    print("\n✅ Database seeded successfully with realistic product catalog!")

if __name__ == "__main__":
    seed()
