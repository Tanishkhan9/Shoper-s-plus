import sqlite3

def migrate_supplier_link():
    try:
        conn = sqlite3.connect('database.db')
        cur = conn.cursor()
        
        # Check if columns exist
        cur.execute("PRAGMA table_info(products)")
        columns = [info[1] for info in cur.fetchall()]
        
        if 'supplier_id' not in columns:
            print("Adding supplier_id column to products table...")
            cur.execute("ALTER TABLE products ADD COLUMN supplier_id INTEGER")
            conn.commit()
            print("Migration successful: supplier_id column added.")
        else:
            print("Migration skipped: supplier_id column already exists.")
            
        conn.close()
    except Exception as e:
        print(f"Migration failed: {e}")

if __name__ == "__main__":
    migrate_supplier_link()
