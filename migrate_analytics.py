import sqlite3
import os

DB_PATH = "database.db"

def migrate():
    """Add analytics and commission tracking to database"""
    print("Starting analytics migration...")
    
    if not os.path.exists(DB_PATH):
        print("Error: database.db not found!")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    try:
        # 1. Check if user_id column exists in transactions
        cur.execute("PRAGMA table_info(transactions)")
        columns = [col[1] for col in cur.fetchall()]
        
        if 'user_id' not in columns:
            print("Adding user_id column to transactions...")
            cur.execute("ALTER TABLE transactions ADD COLUMN user_id INTEGER")
            print("✓ Added user_id column")
        else:
            print("✓ user_id column already exists")
        
        # 2. Check if sale_date column exists
        if 'sale_date' not in columns:
            print("Adding sale_date column to transactions...")
            cur.execute("ALTER TABLE transactions ADD COLUMN sale_date TIMESTAMP")
            # Update existing rows to have current timestamp
            cur.execute("UPDATE transactions SET sale_date = CURRENT_TIMESTAMP WHERE sale_date IS NULL")
            print("✓ Added sale_date column")
        else:
            print("✓ sale_date column already exists")
        
        # 3. Create commission_rates table
        print("Creating commission_rates table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS commission_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE,
                rate_percentage REAL DEFAULT 5.0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        print("✓ Created commission_rates table")
        
        # 4. Add indexes for performance
        print("Adding indexes...")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON transactions(user_id)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_transactions_sale_date ON transactions(sale_date)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_transactions_store_id ON transactions(store_id)")
        print("✓ Added indexes")
        
        # 5. Set default commission rates for existing workers
        print("Setting default commission rates for workers...")
        cur.execute("""
            INSERT OR IGNORE INTO commission_rates (user_id, rate_percentage)
            SELECT id, 5.0 FROM users WHERE role IN ('worker', 'manager')
        """)
        print("✓ Set default commission rates")
        
        conn.commit()
        print("\n✅ Migration completed successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"\n❌ Migration failed: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
