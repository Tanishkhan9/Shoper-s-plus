import sqlite3

def migrate_users_extended():
    try:
        conn = sqlite3.connect('database.db')
        cur = conn.cursor()
        
        # Check if columns exist
        cur.execute("PRAGMA table_info(users)")
        columns = [info[1] for info in cur.fetchall()]
        
        if 'store_id' not in columns:
            print("Adding store_id column to users table...")
            cur.execute("ALTER TABLE users ADD COLUMN store_id INTEGER")
            conn.commit()
            print("Migration successful: store_id column added.")
        else:
            print("Migration skipped: store_id column already exists.")
            
        if 'city' not in columns:
            print("Adding city column to users table...")
            cur.execute("ALTER TABLE users ADD COLUMN city TEXT")
            conn.commit()
            print("Migration successful: city column added.")
        else:
            print("Migration skipped: city column already exists.")
            
        conn.close()
    except Exception as e:
        print(f"Migration failed: {e}")

if __name__ == "__main__":
    migrate_users_extended()
