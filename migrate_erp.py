import sqlite3
import os

DB_PATH = "database.db"

def migrate():
    """Add Advanced ERP features to database"""
    print("Starting ERP migration...")
    
    if not os.path.exists(DB_PATH):
        print("Error: database.db not found!")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    try:
        # 1. Add cost_price to products
        cur.execute("PRAGMA table_info(products)")
        columns = [col[1] for col in cur.fetchall()]
        if 'cost_price' not in columns:
            print("Adding cost_price column to products...")
            cur.execute("ALTER TABLE products ADD COLUMN cost_price REAL")
            # Set default cost_price to 70% of current price
            cur.execute("UPDATE products SET cost_price = price * 0.7")
            print("✓ Added cost_price column")
        
        # 2. Create suppliers table
        print("Creating suppliers table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact_person TEXT,
                email TEXT,
                phone TEXT,
                address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Created suppliers table")

        # 3. Create activity_logs table
        print("Creating activity_logs table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        print("✓ Created activity_logs table")

        # 4. Create coupons table
        print("Creating coupons table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS coupons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                discount_type TEXT CHECK(discount_type IN ('percentage', 'fixed')) NOT NULL,
                discount_value REAL NOT NULL,
                expiry_date TIMESTAMP,
                active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Created coupons table")

        # 5. Create purchase_orders table
        print("Creating purchase_orders table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS purchase_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_id INTEGER,
                product_id INTEGER,
                quantity INTEGER,
                cost_at_order REAL,
                status TEXT CHECK(status IN ('pending', 'received', 'cancelled')) DEFAULT 'pending',
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        print("✓ Created purchase_orders table")

        # 6. Add some sample suppliers if none exist
        cur.execute("SELECT COUNT(*) FROM suppliers")
        if cur.fetchone()[0] == 0:
            print("Adding sample suppliers...")
            suppliers = [
                ("Global Tech Distribution", "John Smith", "sales@globaltech.com", "+1-555-0101", "Silicon Valley, CA"),
                ("Retail Prime Supplies", "Sarah Chen", "Sarah@primesupplies.net", "+1-555-0202", "Chicago, IL"),
                ("Innovation Logistics", "Mike Ross", "orders@innovation.io", "+1-555-0303", "Austin, TX")
            ]
            cur.executemany("INSERT INTO suppliers (name, contact_person, email, phone, address) VALUES (?,?,?,?,?)", suppliers)
            print("✓ Added sample suppliers")

        conn.commit()
        print("\n✅ ERP Migration completed successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ Migration failed: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
