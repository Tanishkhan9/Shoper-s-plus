import sqlite3

DB_NAME = "database.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        category TEXT,
        brand TEXT,
        price REAL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS stores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        store_name TEXT,
        city TEXT,
        branch TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        store_id INTEGER,
        quantity INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        role TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        store_id INTEGER,
        quantity INTEGER,
        total_price REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


# ---------- PRODUCT ----------
def insert_product(name, category, brand, price, cost_price=None, image_path=None, supplier_id=None):
    if cost_price is None:
        cost_price = price * 0.7  # Default to 70% if not provided
        
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO products (name, category, brand, price, cost_price, image_path, supplier_id) VALUES (?,?,?,?,?,?,?)",
        (name, category, brand, price, cost_price, image_path, supplier_id)
    )
    conn.commit()
    conn.close()


def fetch_products(search=""):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.id, p.name, p.category, p.brand, p.price, p.image_path, s.name as supplier_name
        FROM products p
        LEFT JOIN suppliers s ON p.supplier_id = s.id
        WHERE p.name LIKE ?
    """, (f"%{search}%",))
    rows = cur.fetchall()
    conn.close()
    return rows

def search_products_by_city(query, city):
    """
    Search products available in stores within a specific city.
    Returns: [(product_id, name, category, brand, price, image_path, store_name, store_city, stock, store_id, branch), ...]
    Sorted by price (low to high)
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT DISTINCT 
            p.id, p.name, p.category, p.brand, p.price, p.image_path,
            s.store_name, s.city, i.quantity, s.id as store_id, s.Branch
        FROM products p
        JOIN inventory i ON p.id = i.product_id
        JOIN stores s ON i.store_id = s.id
        WHERE (p.name LIKE ? OR p.category LIKE ? OR p.brand LIKE ?)
        AND s.city LIKE ?
        AND i.quantity > 0
        ORDER BY p.price ASC
    """, (f"%{query}%", f"%{query}%", f"%{query}%", f"%{city}%"))
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_product(product_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE id=?", (product_id,))
    cur.execute("DELETE FROM inventory WHERE product_id=?", (product_id,))
    conn.commit()
    conn.close()


# ---------- STORE + INVENTORY ----------
def insert_sample_stores_inventory():
    conn = get_connection()
    cur = conn.cursor()

    # stores
    cur.execute("INSERT OR IGNORE INTO stores VALUES (1,'Tech Store','Delhi','CP')")
    cur.execute("INSERT OR IGNORE INTO stores VALUES (2,'Mega Electronics','Noida','Sec-18')")
    cur.execute("INSERT OR IGNORE INTO stores VALUES (3,'Auto Hub','Gurgaon','DLF')")

    # inventory (product_id, store_id, quantity)
    cur.execute("INSERT OR IGNORE INTO inventory VALUES (1,1,1,15)")
    cur.execute("INSERT OR IGNORE INTO inventory VALUES (2,1,2,5)")
    cur.execute("INSERT OR IGNORE INTO inventory VALUES (3,1,3,20)")

    # default admin user (password: admin123 -> just a placeholder hash for now, real hashing in auth.py)
    # We will use the auth.py to properly hash later, but for seeding we can put a known hash if we pre-calculate it,
    # or just rely on the UI registration to create the first user.
    # For now, let's leave the users table empty or insert one if needed.
    # Let's insert a default 'admin' user with a simple hash (e.g. SHA256 of 'admin'). 
    # In a real app we'd import hashlib here, but let's keep database.py clean of auth logic imports if possible.
    
    conn.commit()
    conn.close()


def fetch_store_availability(product_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.store_name, s.city, i.quantity
        FROM inventory i
        JOIN stores s ON i.store_id = s.id
        WHERE i.product_id = ?
    """, (product_id,))
    rows = cur.fetchall()
    conn.close()
    return rows
    return rows


# ---------- AUTHENTICATION ----------
def add_user(username, password_hash, email, role="user", store_id=None, city=None):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username, password_hash, email, role, store_id, city) VALUES (?,?,?,?,?,?)",
            (username, password_hash, email, role, store_id, city)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def verify_user(username):
    """Returns (id, password_hash, role, store_id, city) if user exists, else None"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, password_hash, role, store_id, city FROM users WHERE username=?", (username,))
    row = cur.fetchone()
    conn.close()
    return row

def fetch_stores():
    """Returns list of (id, store_name, city) for all stores"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, store_name, city FROM stores")
    rows = cur.fetchall()
    conn.close()
    return rows

def add_inventory(product_id, store_id, quantity):
    """Add or update inventory for a product at a store"""
    conn = get_connection()
    cur = conn.cursor()
    # Check if entry exists
    cur.execute("SELECT id, quantity FROM inventory WHERE product_id=? AND store_id=?", (product_id, store_id))
    existing = cur.fetchone()
    if existing:
        # Update
        new_qty = existing[1] + quantity
        cur.execute("UPDATE inventory SET quantity=? WHERE id=?", (new_qty, existing[0]))
    else:
        # Insert
        cur.execute("INSERT INTO inventory (product_id, store_id, quantity) VALUES (?,?,?)", (product_id, store_id, quantity))
    conn.commit()
    conn.close()


# ---------- TRANSACTIONS ----------
def record_transaction(product_id, store_id, quantity, total_price, user_id=None):
    conn = get_connection()
    cur = conn.cursor()
    
    # 1. Deduct from inventory
    cur.execute("""
        UPDATE inventory 
        SET quantity = quantity - ? 
        WHERE product_id = ? AND store_id = ? AND quantity >= ?
    """, (quantity, product_id, store_id, quantity))
    
    if cur.rowcount == 0:
        conn.rollback()
        conn.close()
        return False # Not enough stock or invalid product/store

    # 2. Record transaction
    cur.execute("""
        INSERT INTO transactions (product_id, store_id, quantity, total_price, user_id)
        VALUES (?, ?, ?, ?, ?)
    """, (product_id, store_id, quantity, total_price, user_id))
    
    conn.commit()
    conn.close()
    return True

def get_sales_data():
    conn = get_connection()
    cur = conn.cursor()
    # Get total sales per product name
    cur.execute("""
        SELECT p.name, SUM(t.total_price) as revenue
        FROM transactions t
        JOIN products p ON t.product_id = p.id
        GROUP BY p.name
        ORDER BY revenue DESC
        LIMIT 5
    """)
    rows = cur.fetchall()
    conn.close()
    return rows

def get_low_stock_products(store_id, threshold=5):
    """Get products with stock below threshold for a specific store"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.id, p.name, p.category, i.quantity
        FROM products p
        JOIN inventory i ON p.id = i.product_id
        WHERE i.store_id = ? AND i.quantity < ?
        ORDER BY i.quantity ASC
    """, (store_id, threshold))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_trending_products(city, limit=5):
    """Get most sold products in a specific city"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.id, p.name, p.category, p.price, COUNT(t.id) as sales_count
        FROM transactions t
        JOIN products p ON t.product_id = p.id
        JOIN stores s ON t.store_id = s.id
        WHERE s.city LIKE ?
        GROUP BY p.id
        ORDER BY sales_count DESC
        LIMIT ?
    """, (f"%{city}%", limit))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_sales_by_category():
    """Get total sales revenue grouped by category"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.category, SUM(t.total_price) as revenue, COUNT(t.id) as sales_count
        FROM transactions t
        JOIN products p ON t.product_id = p.id
        GROUP BY p.category
        ORDER BY revenue DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows

def get_sales_by_brand(category=None):
    """Get total sales revenue grouped by brand, optionally filtered by category"""
    conn = get_connection()
    cur = conn.cursor()
    if category:
        cur.execute("""
            SELECT p.brand, SUM(t.total_price) as revenue, COUNT(t.id) as sales_count
            FROM transactions t
            JOIN products p ON t.product_id = p.id
            WHERE p.category = ?
            GROUP BY p.brand
            ORDER BY revenue DESC
        """, (category,))
    else:
        cur.execute("""
            SELECT p.brand, SUM(t.total_price) as revenue, COUNT(t.id) as sales_count
            FROM transactions t
            JOIN products p ON t.product_id = p.id
            GROUP BY p.brand
            ORDER BY revenue DESC
        """)
    rows = cur.fetchall()
    conn.close()
    return rows

def fetch_product_stores(product_id):
    """Returns (store_id, store_name, quantity) for a product"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.id, s.store_name, i.quantity
        FROM inventory i
        JOIN stores s ON i.store_id = s.id
        WHERE i.product_id = ? AND i.quantity > 0
    """, (product_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

# ---------- ANALYTICS & COMMISSION ----------

def get_worker_performance(store_id=None, start_date=None, end_date=None):
    """Get worker performance metrics"""
    conn = get_connection()
    cur = conn.cursor()
    
    query = """
        SELECT u.id, u.username, COUNT(t.id) as sales_count, COALESCE(SUM(t.total_price), 0) as total_revenue
        FROM users u
        LEFT JOIN transactions t ON u.id = t.user_id
        WHERE u.role IN ('worker', 'manager')
    """
    params = []
    
    if store_id:
        query += " AND t.store_id = ?"
        params.append(store_id)
    
    if start_date:
        query += " AND t.sale_date >= ?"
        params.append(start_date)
    
    if end_date:
        query += " AND t.sale_date <= ?"
        params.append(end_date)
    
    query += " GROUP BY u.id ORDER BY total_revenue DESC"
    
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return rows

def calculate_commission(user_id, start_date=None, end_date=None):
    """Calculate commission for a worker"""
    conn = get_connection()
    cur = conn.cursor()
    
    # Get commission rate
    cur.execute("SELECT rate_percentage FROM commission_rates WHERE user_id = ?", (user_id,))
    rate_row = cur.fetchone()
    rate = rate_row[0] if rate_row else 5.0
    
    # Get total sales
    query = "SELECT COALESCE(SUM(total_price), 0) FROM transactions WHERE user_id = ?"
    params = [user_id]
    
    if start_date:
        query += " AND sale_date >= ?"
        params.append(start_date)
    
    if end_date:
        query += " AND sale_date <= ?"
        params.append(end_date)
    
    cur.execute(query, params)
    total_sales = cur.fetchone()[0]
    
    conn.close()
    
    commission = (total_sales * rate) / 100
    return (total_sales, rate, commission)

def get_commission_rate(user_id):
    """Get commission rate for a user"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT rate_percentage FROM commission_rates WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else 5.0

def set_commission_rate(user_id, rate):
    """Set commission rate for a user"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO commission_rates (user_id, rate_percentage, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
    """, (user_id, rate))
    conn.commit()
    conn.close()
    return True

def get_sales_history(store_id=None, user_id=None, product_id=None, start_date=None, end_date=None):
    """Get detailed sales history with filters"""
    conn = get_connection()
    cur = conn.cursor()
    
    query = """
        SELECT t.sale_date, u.username, p.name, s.store_name, t.quantity, t.total_price
        FROM transactions t
        LEFT JOIN users u ON t.user_id = u.id
        JOIN products p ON t.product_id = p.id
        JOIN stores s ON t.store_id = s.id
        WHERE 1=1
    """
    params = []
    
    if store_id:
        query += " AND t.store_id = ?"
        params.append(store_id)
    
    if user_id:
        query += " AND t.user_id = ?"
        params.append(user_id)
    
    if product_id:
        query += " AND t.product_id = ?"
        params.append(product_id)
    
    if start_date:
        query += " AND t.sale_date >= ?"
        params.append(start_date)
    
    if end_date:
        query += " AND t.sale_date <= ?"
        params.append(end_date)
    
    query += " ORDER BY t.sale_date DESC"
    
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return rows

def get_key_metrics(store_id=None, start_date=None, end_date=None):
    """Get key business metrics"""
    conn = get_connection()
    cur = conn.cursor()
    
    where_clause = "WHERE 1=1"
    params = []
    
    if store_id:
        where_clause += " AND t.store_id = ?"
        params.append(store_id)
    
    if start_date:
        where_clause += " AND t.sale_date >= ?"
        params.append(start_date)
    
    if end_date:
        where_clause += " AND t.sale_date <= ?"
        params.append(end_date)
    
    # Total revenue and sales count
    cur.execute(f"SELECT COALESCE(SUM(t.total_price), 0), COUNT(*) FROM transactions t {where_clause}", params)
    total_revenue, total_sales = cur.fetchone()
    
    # Average sale value
    avg_sale = total_revenue / total_sales if total_sales > 0 else 0
    
    # Top worker
    cur.execute(f"""
        SELECT u.username, SUM(t.total_price) as revenue
        FROM transactions t
        JOIN users u ON t.user_id = u.id
        {where_clause} AND t.user_id IS NOT NULL
        GROUP BY u.id
        ORDER BY revenue DESC
        LIMIT 1
    """, params)
    top_worker_row = cur.fetchone()
    top_worker = top_worker_row[0] if top_worker_row else "N/A"
    
    conn.close()
    return (total_revenue, total_sales, avg_sale, top_worker)

# ---------- ERP: AUDITING, PROFIT & SUPPLIERS ----------

def log_activity(user_id, action, details=None):
    """Log user activity for auditing"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO activity_logs (user_id, action, details) VALUES (?,?,?)",
        (user_id, action, details)
    )
    conn.commit()
    conn.close()

def get_audit_logs(limit=100):
    """Retrieve recent activity logs for admins"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT l.timestamp, u.username, u.role, l.action, l.details
        FROM activity_logs l
        LEFT JOIN users u ON l.user_id = u.id
        ORDER BY l.timestamp DESC
        LIMIT ?
    """, (limit,))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_net_profit_data(store_id=None, start_date=None, end_date=None):
    """Get profit metrics: revenue vs cost"""
    conn = get_connection()
    cur = conn.cursor()
    
    query = """
        SELECT 
            COALESCE(SUM(t.total_price), 0) as revenue,
            COALESCE(SUM(p.cost_price * t.quantity), 0) as total_cost
        FROM transactions t
        JOIN products p ON t.product_id = p.id
        WHERE 1=1
    """
    params = []
    
    if store_id:
        query += " AND t.store_id = ?"
        params.append(store_id)
    
    if start_date:
        query += " AND t.sale_date >= ?"
        params.append(start_date)
    
    if end_date:
        query += " AND t.sale_date <= ?"
        params.append(end_date)
    
    cur.execute(query, params)
    revenue, cost = cur.fetchone()
    conn.close()
    
    profit = revenue - cost
    margin = (profit / revenue * 100) if revenue > 0 else 0
    
    return {
        "revenue": revenue,
        "cost": cost,
        "profit": profit,
        "margin": margin
    }

def get_suppliers():
    """Fetch all suppliers"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, contact_person, email, phone, address FROM suppliers ORDER BY name")
    rows = cur.fetchall()
    conn.close()
    return rows

def create_supplier(name, contact, email, phone, address):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO suppliers (name, contact_person, email, phone, address) VALUES (?,?,?,?,?)",
        (name, contact, email, phone, address)
    )
    conn.commit()
    conn.close()

def create_coupon(code, discount_type, value, expiry=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO coupons (code, discount_type, discount_value, expiry_date) VALUES (?,?,?,?)",
        (code, discount_type, value, expiry)
    )
    conn.commit()
    conn.close()

def validate_coupon(code):
    """Check if a coupon is valid and return its value"""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT discount_type, discount_value 
        FROM coupons 
        WHERE code = ? AND active = 1 AND (expiry_date IS NULL OR expiry_date > CURRENT_TIMESTAMP)
    """, (code,))
    row = cur.fetchone()
    conn.close()
    return row  # (type, value) or None

def get_demand_forecast():
    """
    Burn Rate calculation:
    Units sold / Days since first sale (last 30 days)
    Returns: [(product_name, stock, burn_rate, days_remaining), ...]
    """
    conn = get_connection()
    cur = conn.cursor()
    
    # Calculate daily burn rate over last 30 days
    cur.execute("""
        SELECT 
            p.name, 
            SUM(i.quantity) as total_stock,
            COALESCE(SUM(t.quantity), 0) / 30.0 as daily_burn_rate
        FROM products p
        JOIN inventory i ON p.id = i.product_id
        LEFT JOIN transactions t ON p.id = t.product_id 
            AND t.sale_date > datetime('now', '-30 days')
        GROUP BY p.id
        ORDER BY daily_burn_rate DESC
    """)
    rows = cur.fetchall()
    conn.close()
    
    results = []
    for row in rows:
        name, stock, burn_rate = row
        days_rem = round(stock / burn_rate) if burn_rate > 0 else 999
        results.append((name, stock, round(burn_rate, 2), days_rem))
        
    return results
