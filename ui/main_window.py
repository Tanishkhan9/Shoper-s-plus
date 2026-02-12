from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QTableWidget, QLineEdit, QPushButton, QLabel, 
    QTableWidgetItem, QTabWidget, QComboBox, QSpinBox, 
    QMessageBox, QHeaderView, QAction, QFileDialog, QFrame,
    QApplication
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from logic import database, auth
from ui.dashboard import Dashboard
from ui.commission_tab import CommissionTab
from ui.sales_history_tab import SalesHistoryTab
from ui.supplier_tab import SupplierTab
from ui.forecasting_tab import ForecastingTab
from ui.audit_tab import AuditTab
import os
import shutil
import csv
from logic import theme_manager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_role = auth.CURRENT_USER['role'] if auth.CURRENT_USER else 'guest'
        self.current_store_id = auth.CURRENT_USER.get('store_id')
        self.current_city = auth.CURRENT_USER.get('city')
        
        # Build title with context
        title = f"Sales Database - {auth.CURRENT_USER['username']} ({self.current_role.capitalize()})"
        if self.current_role in ['manager', 'worker'] and self.current_store_id:
            # Get store name
            stores = database.fetch_stores()
            store_name = next((s[1] for s in stores if s[0] == self.current_store_id), "Unknown")
            title += f" - {store_name}"
        elif self.current_role == 'customer' and self.current_city:
            title += f" - {self.current_city}"
        
        self.setWindowTitle(title)
        self.setGeometry(100, 100, 1200, 700)
        
        self.dashboard_tab = Dashboard()
        
        self.init_ui()
        self.load_products()
        self.apply_permissions()
        self.toggle_theme() # Apply initial theme (dark by default)

    def init_ui(self):
        # Menu Bar
        menubar = self.menuBar()
        file_menu = menubar.addMenu("File")
        
        view_menu = menubar.addMenu("View")
        self.dark_mode_action = QAction("🌙 Dark Mode", self, checkable=True)
        self.dark_mode_action.setChecked(True)
        self.dark_mode_action.triggered.connect(self.toggle_theme)
        view_menu.addAction(self.dark_mode_action)
        # Logout Action
        logout_action = QAction("Logout", self)
        logout_action.triggered.connect(self.logout)
        file_menu.addAction(logout_action)
        
        # Export Action
        export_action = QAction("Export Sales to CSV", self)
        export_action.triggered.connect(self.export_data)
        file_menu.addAction(export_action)

        # Tabs
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        role = self.current_role

        # 1. Inventory Tab (All roles see this, but permissions differ)
        self.create_inventory_tab()
        self.tabs.addTab(self.inventory_widget, "Inventory Management")

        # 2. Sales Tab (Only Manager, Admin, Worker)
        if role in ['manager', 'admin', 'worker']:
            self.create_sales_tab()
            self.tabs.addTab(self.sales_widget, "Sales & Billing")

        # 3. Product Search Tab (Only Customer)
        if role == 'customer':
            self.create_search_tab()
            self.tabs.addTab(self.search_widget, "Product Search")

        # 4. Commissions Tab (Only Manager, Admin)
        if role in ['manager', 'admin']:
            self.commission_tab = CommissionTab()
            self.tabs.addTab(self.commission_tab, "Commissions")

        # 5. History Tab (Only Manager, Admin, Worker)
        if role in ['manager', 'admin', 'worker']:
            self.history_tab = SalesHistoryTab()
            self.tabs.addTab(self.history_tab, "History")

        # 6. Supplier Tab (Only Manager, Admin)
        if role in ['manager', 'admin']:
            self.supplier_tab = SupplierTab()
            self.tabs.addTab(self.supplier_tab, "Suppliers")

        # 7. Forecasting Tab (Only Manager, Admin)
        if role in ['manager', 'admin']:
            self.forecasting_tab = ForecastingTab()
            self.tabs.addTab(self.forecasting_tab, "Demand Forecast")

        # 8. Activity Logs Tab (Only Admin)
        if role == 'admin':
            self.audit_tab = AuditTab()
            self.tabs.addTab(self.audit_tab, "Activity Logs")

        # 9. Dashboard (Only Manager, Admin)
        if role in ['manager', 'admin']:
            self.dashboard_tab = Dashboard()
            self.tabs.addTab(self.dashboard_tab, "Dashboard")
        
        self.tabs.currentChanged.connect(self.on_tab_change)

    def apply_permissions(self):
        """Apply Role-Based Access Control on content within tabs"""
        role = self.current_role
        
        # Hide controls in Inventory tab for restricted roles
        if role in ['customer', 'worker']:
            # Hide Add/Delete controls in Inventory
            self.add_btn.hide()
            self.del_btn.hide()
            self.input_frame.hide() # Hide all input fields

    def on_tab_change(self, index):
        widget = self.tabs.widget(index)
        
        # Safe checks because some tabs might not exist
        if hasattr(self, 'sales_widget') and widget == self.sales_widget:
            self.load_sale_products()
        elif hasattr(self, 'commission_tab') and widget == self.commission_tab:
            self.commission_tab.load_data()
        elif hasattr(self, 'history_tab') and widget == self.history_tab:
            self.history_tab.load_history()
        elif hasattr(self, 'supplier_tab') and widget == self.supplier_tab:
            self.supplier_tab.load_suppliers()
        elif hasattr(self, 'forecasting_tab') and widget == self.forecasting_tab:
            self.forecasting_tab.load_forecast()
        elif hasattr(self, 'audit_tab') and widget == self.audit_tab:
            self.audit_tab.load_logs()

    # ---------------- INVENTORY TAB ----------------
    def create_inventory_tab(self):
        self.inventory_widget = QWidget()
        main = QHBoxLayout()

        # Left Panel (Products)
        left = QVBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search product...")
        self.search_input.textChanged.connect(self.load_products)

        # Input Frame (Group inputs to easily hide them)
        self.input_frame = QFrame()
        input_layout = QVBoxLayout()
        self.name_input = QLineEdit(); self.name_input.setPlaceholderText("Name")
        self.cat_input = QLineEdit(); self.cat_input.setPlaceholderText("Category")
        self.brand_input = QLineEdit(); self.brand_input.setPlaceholderText("Brand")
        self.price_input = QLineEdit(); self.price_input.setPlaceholderText("Price")
        self.cost_input = QLineEdit(); self.cost_input.setPlaceholderText("Cost Price")
        
        self.supplier_combo = QComboBox()
        self.supplier_combo.setPlaceholderText("Select Supplier")
        self.load_suppliers_into_combo()
        
        self.img_btn = QPushButton("Browse Image")
        self.img_btn.clicked.connect(self.browse_image)
        self.selected_image_path = None
        self.img_label_path = QLabel("No image selected")

        self.import_btn = QPushButton("📥 Bulk Import (CSV)")
        self.import_btn.clicked.connect(self.bulk_import_csv)
        self.import_btn.setStyleSheet("background-color: #607D8B; color: white; margin-top: 10px;")

        input_layout.addWidget(self.name_input)
        input_layout.addWidget(self.cat_input)
        input_layout.addWidget(self.brand_input)
        input_layout.addWidget(self.price_input)
        input_layout.addWidget(self.cost_input)
        input_layout.addWidget(QLabel("Supplier:"))
        input_layout.addWidget(self.supplier_combo)
        input_layout.addWidget(self.img_btn)
        input_layout.addWidget(self.img_label_path)
        input_layout.addWidget(self.import_btn)
        self.input_frame.setLayout(input_layout)

        self.add_btn = QPushButton("Add Product")
        self.del_btn = QPushButton("Delete Selected")

        self.add_btn.clicked.connect(self.add_product)
        self.del_btn.clicked.connect(self.delete_product)

        self.product_table = QTableWidget()
        self.product_table.setColumnCount(6)
        self.product_table.setHorizontalHeaderLabels(["ID", "Name", "Category", "Brand", "Price", "Supplier"])
        self.product_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.product_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.product_table.cellClicked.connect(self.show_product_details)

        left.addWidget(QLabel("Product Management"))
        left.addWidget(self.search_input)
        left.addWidget(self.input_frame)
        left.addWidget(self.add_btn)
        left.addWidget(self.del_btn)
        left.addWidget(self.product_table)

        # Right Panel (Store Availability & Image)
        right = QVBoxLayout()
        
        self.product_image_label = QLabel("Select a product to view image")
        self.product_image_label.setAlignment(Qt.AlignCenter)
        self.product_image_label.setFixedSize(300, 300)
        self.product_image_label.setStyleSheet("border: 1px solid gray; background: #f0f0f0;")
        
        self.store_table = QTableWidget()
        self.store_table.setColumnCount(3)
        self.store_table.setHorizontalHeaderLabels(["Store", "City", "Stock"])
        self.store_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.store_table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        right.addWidget(self.product_image_label)
        right.addWidget(QLabel("Store Availability"))
        right.addWidget(self.store_table)

        main.addLayout(left, 60)
        main.addLayout(right, 40)
        self.inventory_widget.setLayout(main)

    def load_suppliers_into_combo(self):
        self.supplier_combo.clear()
        self.supplier_combo.addItem("No Supplier", None)
        suppliers = database.get_suppliers()
        for s in suppliers:
            # s: id, name, contact_person, email, phone, address
            self.supplier_combo.addItem(s[1], s[0])

    def browse_image(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Open file', '', "Image files (*.jpg *.png)")
        if fname:
            self.selected_image_path = fname
            self.img_label_path.setText(os.path.basename(fname))

    def load_products(self):
        self.product_table.setRowCount(0)
        rows = database.fetch_products(self.search_input.text())
        for r, row in enumerate(rows):
            self.product_table.insertRow(r)
            # row: id, name, category, brand, price, image_path, supplier_name
            for c in range(5):
                self.product_table.setItem(r, c, QTableWidgetItem(str(row[c])))
            
            # Supplier name column
            supplier_name = row[6] if len(row) > 6 and row[6] else "N/A"
            self.product_table.setItem(r, 5, QTableWidgetItem(supplier_name))

            # Store image path in user data of the first item
            self.product_table.item(r, 0).setData(Qt.UserRole, row[5])

    def add_product(self):
        if not self.name_input.text(): return
        try:
            price = float(self.price_input.text())
            cost = float(self.cost_input.text()) if self.cost_input.text() else None
            
            final_img_path = None
            if self.selected_image_path:
                # Copy image to local images folder
                if not os.path.exists("images"): os.makedirs("images")
                basename = os.path.basename(self.selected_image_path)
                final_img_path = os.path.join("images", basename)
                shutil.copy(self.selected_image_path, final_img_path)

            supplier_id = self.supplier_combo.currentData()

            database.insert_product(
                self.name_input.text(), self.cat_input.text(),
                self.brand_input.text(), price, cost, final_img_path, supplier_id
            )
            
            database.log_activity(auth.CURRENT_USER['id'], "Product Added", f"Added {self.name_input.text()}")
            
            # If manager, automatically add stock to their store
            if self.current_role == 'manager' and self.current_store_id:
                # Get the last inserted product ID
                products = database.fetch_products(self.name_input.text())
                if products:
                    new_product_id = products[0][0]  # Assuming it's the first result
                    database.add_inventory(new_product_id, self.current_store_id, 10)  # Default 10 units
                    QMessageBox.information(self, "Success", "Product added with 10 units to your store!")
            
            self.load_products()
            for i in [self.name_input, self.cat_input, self.brand_input, self.price_input, self.cost_input]: i.clear()
            self.img_label_path.setText("No image selected")
            self.selected_image_path = None
        except ValueError:
            QMessageBox.warning(self, "Error", "Invalid Price/Cost")

    def bulk_import_csv(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Import Products', '', "CSV files (*.csv)")
        if not fname: return
        
        try:
            # Use 'utf-8-sig' to handle Byte Order Mark (BOM) often found in Excel CSVs
            with open(fname, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                
                # Check for empty headers
                if not reader.fieldnames:
                    QMessageBox.warning(self, "Error", "CSV file appears to be empty or has no headers")
                    return
                
                # Create a mapping for case-insensitive lookup
                header_map = {name.strip().lower(): name for name in reader.fieldnames}
                
                count = 0
                supplier_id = self.supplier_combo.currentData()
                
                for row in reader:
                    def get_val(key, default=""):
                        actual_key = header_map.get(key.lower())
                        val = row.get(actual_key, default) if actual_key else default
                        return val.strip() if isinstance(val, str) else val

                    name = get_val('name')
                    category = get_val('category', 'General')
                    brand = get_val('brand', 'Generic')
                    
                    # Robust Price conversion
                    price_str = get_val('price', '0').replace('$', '').replace(',', '')
                    try:
                        price = float(price_str)
                    except ValueError:
                        price = 0.0
                        
                    # Robust Cost conversion
                    cost_str = get_val('cost_price', '').replace('$', '').replace(',', '')
                    try:
                        cost = float(cost_str) if cost_str else None
                    except ValueError:
                        cost = None

                    if name:
                        database.insert_product(name, category, brand, price, cost, None, supplier_id)
                        count += 1
                
                database.log_activity(auth.CURRENT_USER['id'], "Bulk Import", f"Imported {count} items")
                QMessageBox.information(self, "Success", f"Imported {count} products!")
                self.load_products()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Import failed: {e}")

    def delete_product(self):
        row = self.product_table.currentRow()
        if row < 0: return
        product_id = self.product_table.item(row, 0).text()
        database.delete_product(product_id)
        self.load_products()
        self.store_table.setRowCount(0)
        self.product_image_label.setText("Select a product")

    def show_product_details(self, row, col):
        self.show_store_availability(row)
        self.show_product_image(row)

    def show_product_image(self, row):
        img_path = self.product_table.item(row, 0).data(Qt.UserRole)
        if img_path and os.path.exists(img_path):
            pixmap = QPixmap(img_path)
            self.product_image_label.setPixmap(pixmap.scaled(300, 300, Qt.KeepAspectRatio))
        else:
            self.product_image_label.setText("No Image Available")

    def show_store_availability(self, row):
        try:
            product_id = self.product_table.item(row, 0).text()
            data = database.fetch_store_availability(product_id)
            
            # If customer, sort by city (their city first)
            if self.current_role == 'customer' and self.current_city:
                # Separate stores by city match
                matching_city = [d for d in data if d[1].lower() == self.current_city.lower()]
                other_cities = [d for d in data if d[1].lower() != self.current_city.lower()]
                data = matching_city + other_cities
            
            self.store_table.setRowCount(0)
            for r, store in enumerate(data):
                self.store_table.insertRow(r)
                for c, val in enumerate(store):
                    item = QTableWidgetItem(str(val))
                    # Highlight customer's city
                    if self.current_role == 'customer' and self.current_city and c == 1 and str(val).lower() == self.current_city.lower():
                        item.setBackground(Qt.yellow)
                    self.store_table.setItem(r, c, item)
        except AttributeError: pass
    
    def logout(self):
        """Logout and close the application"""
        auth.logout()
        self.close()

    # ---------------- PRODUCT SEARCH TAB (Customer) ----------------
    def create_search_tab(self):
        self.search_widget = QWidget()
        main_layout = QVBoxLayout()
        
        # Trending products section
        trending_label = QLabel("<h3>🔥 Trending in Your City</h3>")
        self.trending_table = QTableWidget()
        self.trending_table.setColumnCount(4)
        self.trending_table.setHorizontalHeaderLabels(["Product", "Category", "Price", "Sales"])
        self.trending_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.trending_table.setMaximumHeight(150)
        
        # Load trending products
        if self.current_city:
            trending = database.get_trending_products(self.current_city, 5)
            if trending:  # Only show if there are trending products
                for r, row in enumerate(trending):
                    self.trending_table.insertRow(r)
                    self.trending_table.setItem(r, 0, QTableWidgetItem(row[1]))  # name
                    self.trending_table.setItem(r, 1, QTableWidgetItem(row[2]))  # category
                    self.trending_table.setItem(r, 2, QTableWidgetItem(f"${row[3]:.2f}"))  # price
                    self.trending_table.setItem(r, 3, QTableWidgetItem(f"{row[4]} sales"))  # sales count
            else:
                # Show placeholder if no sales data yet
                self.trending_table.insertRow(0)
                self.trending_table.setItem(0, 0, QTableWidgetItem("No trending data yet. Make some purchases!"))
                self.trending_table.setSpan(0, 0, 1, 4)
        
        # Search bar
        search_layout = QHBoxLayout()
        self.search_query_input = QLineEdit()
        self.search_query_input.setPlaceholderText("Search products by name, category, or brand...")
        
        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.perform_search)
        search_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 8px;")
        
        search_layout.addWidget(self.search_query_input)
        search_layout.addWidget(search_btn)
        
        # Results table
        self.search_results_table = QTableWidget()
        self.search_results_table.setColumnCount(7)
        self.search_results_table.setHorizontalHeaderLabels([
            "Product", "Category", "Brand", "Price", "Store", "Contact", "Stock"
        ])
        self.search_results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.search_results_table.cellDoubleClicked.connect(self.handle_purchase_inquiry)
        
        # Info label
        self.search_info_label = QLabel("Enter a search term to find products available in your city. Double-click a row to inquire about purchase.")
        self.search_info_label.setStyleSheet("color: #666; font-style: italic; padding: 10px;")
        
        main_layout.addWidget(trending_label)
        main_layout.addWidget(self.trending_table)
        main_layout.addWidget(QLabel("<h2>Product Search</h2>"))
        main_layout.addLayout(search_layout)
        main_layout.addWidget(self.search_info_label)
        main_layout.addWidget(self.search_results_table)
        
        self.search_widget.setLayout(main_layout)
    
    def perform_search(self):
        query = self.search_query_input.text()
        if not query:
            QMessageBox.warning(self, "Error", "Please enter a search term")
            return
        
        if not self.current_city:
            QMessageBox.warning(self, "Error", "City information not available")
            return
        
        # Search products in customer's city
        results = database.search_products_by_city(query, self.current_city)
        
        self.search_results_table.setRowCount(0)
        
        if not results:
            self.search_info_label.setText(f"No products found for '{query}' in {self.current_city}")
            return
        
        self.search_info_label.setText(f"Found {len(results)} result(s) in {self.current_city} (sorted by price). Double-click to inquire.")
        
        for r, row in enumerate(results):
            # row: (product_id, name, category, brand, price, image_path, store_name, store_city, stock, store_id, branch)
            self.search_results_table.insertRow(r)
            self.search_results_table.setItem(r, 0, QTableWidgetItem(row[1]))  # Product name
            self.search_results_table.setItem(r, 1, QTableWidgetItem(row[2]))  # Category
            self.search_results_table.setItem(r, 2, QTableWidgetItem(row[3]))  # Brand
            self.search_results_table.setItem(r, 3, QTableWidgetItem(f"${row[4]:.2f}"))  # Price
            self.search_results_table.setItem(r, 4, QTableWidgetItem(row[6]))  # Store name
            self.search_results_table.setItem(r, 5, QTableWidgetItem(row[10] if row[10] else "N/A"))  # Contact/Branch
            self.search_results_table.setItem(r, 6, QTableWidgetItem(str(row[8])))  # Stock
            
            # Store full row data for purchase inquiry
            self.search_results_table.item(r, 0).setData(Qt.UserRole, row)
    
    def handle_purchase_inquiry(self, row, col):
        """Handle double-click on search result to show purchase options"""
        item = self.search_results_table.item(row, 0)
        if not item:
            return
        
        row_data = item.data(Qt.UserRole)
        if not row_data:
            return
        
        # row_data: (product_id, name, category, brand, price, image_path, store_name, store_city, stock, store_id, branch)
        product_name = row_data[1]
        price = row_data[4]
        store_name = row_data[6]
        stock = row_data[8]
        contact = row_data[10] if row_data[10] else "Contact store directly"
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Purchase Inquiry")
        msg.setIcon(QMessageBox.Information)
        msg.setText(f"<h3>{product_name}</h3>")
        msg.setInformativeText(
            f"<b>Price:</b> ${price:.2f}<br>"
            f"<b>Store:</b> {store_name}<br>"
            f"<b>Contact:</b> {contact}<br>"
            f"<b>Available Stock:</b> {stock} units<br><br>"
            f"<i>Contact the store to complete your purchase or reserve this item.</i>"
        )
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()

    # ---------------- SALES TAB (Unchanged logic, just UI structure) ----------------
    def create_sales_tab(self):
        self.sales_widget = QWidget()
        layout = QHBoxLayout()

        # Left: Selection
        left = QVBoxLayout()
        
        self.sale_product_combo = QComboBox()
        self.sale_product_combo.currentIndexChanged.connect(self.update_sale_stores)
        
        self.sale_store_combo = QComboBox()
        
        self.sale_qty = QSpinBox()
        self.sale_qty.setRange(1, 1000)
        
        self.sale_btn = QPushButton("Confirm Sale")
        self.sale_btn.clicked.connect(self.process_sale)
        self.sale_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 10px;")

        left.addWidget(QLabel("Select Product:"))
        left.addWidget(self.sale_product_combo)
        left.addWidget(QLabel("Select Store:"))
        left.addWidget(self.sale_store_combo)
        left.addWidget(QLabel("Quantity:"))
        left.addWidget(self.sale_qty)
        
        left.addWidget(QLabel("Coupon Code:"))
        self.coupon_input = QLineEdit()
        self.coupon_input.setPlaceholderText("Enter code (e.g. SAVE10)")
        left.addWidget(self.coupon_input)
        
        left.addStretch()
        left.addWidget(self.sale_btn)

        # Right: Log
        self.sale_log = QTableWidget()
        self.sale_log.setColumnCount(4)
        self.sale_log.setHorizontalHeaderLabels(["Product", "Store", "Qty", "Total"])
        self.sale_log.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        right = QVBoxLayout()
        right.addWidget(QLabel("Session Sales Log"))
        right.addWidget(self.sale_log)

        layout.addLayout(left, 30)
        layout.addLayout(right, 70)
        self.sales_widget.setLayout(layout)

    def load_sale_products(self):
        self.sale_product_combo.blockSignals(True)
        self.sale_product_combo.clear()
        products = database.fetch_products()
        for p in products:
            # p = (id, name, cat, brand, price, image_path) - adjust index for price
            self.sale_product_combo.addItem(f"{p[1]} (${p[4]})", userData=p)
        self.sale_product_combo.blockSignals(False)
        self.update_sale_stores()

    def update_sale_stores(self):
        self.sale_store_combo.clear()
        idx = self.sale_product_combo.currentIndex()
        if idx < 0: return
        product_data = self.sale_product_combo.itemData(idx)
        if not product_data: return
        product_id = product_data[0]
        stores = database.fetch_product_stores(product_id)
        for s in stores:
            self.sale_store_combo.addItem(f"{s[1]} (Stock: {s[2]})", userData=s)

    def process_sale(self):
        p_idx = self.sale_product_combo.currentIndex()
        s_idx = self.sale_store_combo.currentIndex()
        if p_idx < 0 or s_idx < 0: return

        product_data = self.sale_product_combo.itemData(p_idx)
        store_data = self.sale_store_combo.itemData(s_idx)
        
        product_id = product_data[0]
        product_name = product_data[1]
        price = product_data[4]
        
        store_id = store_data[0]
        max_qty = store_data[2]
        qty = self.sale_qty.value()
        
        if qty > max_qty:
            QMessageBox.warning(self, "Error", f"Insufficient Stock. Max: {max_qty}")
            return
            
        total_price = price * qty
        
        # Apply Coupon
        coupon_code = self.coupon_input.text().strip()
        discount_msg = ""
        if coupon_code:
            coupon = database.validate_coupon(coupon_code)
            if coupon:
                discount_type, discount_val = coupon
                if discount_type == 'percentage':
                    discount_amount = total_price * (discount_val / 100)
                else:
                    discount_amount = min(discount_val, total_price)
                
                total_price -= discount_amount
                discount_msg = f" (Coupon {coupon_code} -${discount_amount:.2f})"
            else:
                QMessageBox.warning(self, "Invalid Coupon", "The coupon code is invalid or expired.")
                return

        user_id = auth.CURRENT_USER['id'] if auth.CURRENT_USER else None
        if database.record_transaction(product_id, store_id, qty, total_price, user_id):
            database.log_activity(user_id, "Sale Recorded", f"Sold {qty} x {product_name}{discount_msg}")
            QMessageBox.information(self, "Success", f"Sold {qty} x {product_name}{discount_msg}")
            row = self.sale_log.rowCount()
            self.sale_log.insertRow(row)
            self.sale_log.setItem(row, 0, QTableWidgetItem(product_name))
            self.sale_log.setItem(row, 1, QTableWidgetItem(store_data[1]))
            self.sale_log.setItem(row, 2, QTableWidgetItem(str(qty)))
            self.sale_log.setItem(row, 3, QTableWidgetItem(f"${total_price:.2f}"))
            self.coupon_input.clear()
            self.update_sale_stores()
        else:
            QMessageBox.critical(self, "Error", "Transaction failed")

    def toggle_theme(self):
        app = QApplication.instance()
        if self.dark_mode_action.isChecked():
            theme_manager.apply_dark_theme(app)
        else:
            theme_manager.apply_light_theme(app)

    def export_data(self):
        from logic import export
        filename, _ = QFileDialog.getSaveFileName(self, "Export Sales", "", "CSV Files (*.csv)")
        if filename:
            success, msg = export.export_sales_to_csv(filename)
            if success: QMessageBox.information(self, "Success", msg)
            else: QMessageBox.critical(self, "Error", f"Export failed: {msg}")
