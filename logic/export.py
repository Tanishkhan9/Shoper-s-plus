import csv
from logic import database

def export_sales_to_csv(filename):
    """Export all transactions to a CSV file."""
    conn = database.get_connection()
    cur = conn.cursor()
    
    # Get all transactions with product and store names
    cur.execute("""
        SELECT t.id, p.name, s.store_name, t.quantity, t.total_price, t.timestamp
        FROM transactions t
        JOIN products p ON t.product_id = p.id
        JOIN stores s ON t.store_id = s.id
        ORDER BY t.timestamp DESC
    """)
    rows = cur.fetchall()
    conn.close()

    try:
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Transaction ID", "Product", "Store", "Quantity", "Total Price", "Date"])
            writer.writerows(rows)
        return True, "Export successful"
    except Exception as e:
        return False, str(e)
