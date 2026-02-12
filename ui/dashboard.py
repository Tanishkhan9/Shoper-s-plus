from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton, QButtonGroup, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

from logic import database, auth

class Dashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.current_view = "category"  # "category" or "brand"
        self.selected_category = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("Sales Dashboard")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title)

        # Low Stock Alerts (Manager only)
        if auth.CURRENT_USER and auth.CURRENT_USER.get('role') == 'manager':
            store_id = auth.CURRENT_USER.get('store_id')
            if store_id:
                layout.addWidget(self.create_low_stock_widget(store_id))

        # Key Metrics
        layout.addWidget(self.create_metrics_widget())

        # Navigation buttons
        nav_layout = QHBoxLayout()
        
        self.category_btn = QPushButton("📊 View by Category")
        self.category_btn.clicked.connect(self.show_category_view)
        self.category_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 10px;")
        
        self.brand_btn = QPushButton("🏷️ View by Brand")
        self.brand_btn.clicked.connect(self.show_brand_view)
        self.brand_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")

        self.worker_btn = QPushButton("👤 View by Worker")
        self.worker_btn.clicked.connect(self.show_worker_view)
        self.worker_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")

        self.profit_btn = QPushButton("📈 View Profit")
        self.profit_btn.clicked.connect(self.show_profit_view)
        self.profit_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")
        
        self.back_btn = QPushButton("⬅️ Back to Categories")
        self.back_btn.clicked.connect(self.show_category_view)
        self.back_btn.setStyleSheet("background-color: #FF9800; color: white; padding: 10px;")
        self.back_btn.hide()
        
        nav_layout.addWidget(self.category_btn)
        nav_layout.addWidget(self.brand_btn)
        nav_layout.addWidget(self.worker_btn)
        nav_layout.addWidget(self.profit_btn)
        nav_layout.addWidget(self.back_btn)
        layout.addLayout(nav_layout)

        # Info label
        self.info_label = QLabel("Click on a category to see brands within it")
        self.info_label.setStyleSheet("color: #666; font-style: italic; padding: 5px;")
        layout.addWidget(self.info_label)

        # Data table
        self.data_table = QTableWidget()
        self.data_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.data_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.data_table.cellDoubleClicked.connect(self.handle_table_click)
        layout.addWidget(self.data_table)

        if MATPLOTLIB_AVAILABLE:
            self.figure = plt.figure(figsize=(8, 4))
            self.canvas = FigureCanvas(self.figure)
            layout.addWidget(self.canvas)
        else:
            layout.addWidget(QLabel("Matplotlib not installed. Cannot display charts."))

        self.setLayout(layout)
        self.show_category_view()

    def create_low_stock_widget(self, store_id):
        widget = QWidget()
        layout = QVBoxLayout()
        
        alert_label = QLabel("⚠️ Low Stock Alerts")
        alert_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #FF5722;")
        layout.addWidget(alert_label)
        
        low_stock_table = QTableWidget()
        low_stock_table.setColumnCount(3)
        low_stock_table.setHorizontalHeaderLabels(["Product", "Category", "Stock"])
        low_stock_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        low_stock_table.setEditTriggers(QTableWidget.NoEditTriggers)
        low_stock_table.setMaximumHeight(200)
        
        low_stock = database.get_low_stock_products(store_id, threshold=10)
        
        if low_stock:
            for r, row in enumerate(low_stock):
                low_stock_table.insertRow(r)
                low_stock_table.setItem(r, 0, QTableWidgetItem(row[1]))  # name
                low_stock_table.setItem(r, 1, QTableWidgetItem(row[2]))  # category
                
                qty_item = QTableWidgetItem(str(row[3]))
                # Color code: Red for critical (<3), Yellow for low (3-9)
                if row[3] < 3:
                    qty_item.setBackground(QColor(255, 200, 200))  # Light red
                elif row[3] < 10:
                    qty_item.setBackground(QColor(255, 255, 200))  # Light yellow
                low_stock_table.setItem(r, 2, qty_item)
        else:
            low_stock_table.insertRow(0)
            low_stock_table.setItem(0, 0, QTableWidgetItem("✓ All products well stocked!"))
            low_stock_table.setSpan(0, 0, 1, 3)
        
        layout.addWidget(low_stock_table)
        widget.setLayout(layout)
        return widget

    def show_category_view(self):
        self.current_view = "category"
        self.selected_category = None
        
        # Update button styles
        self.category_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 10px;")
        self.brand_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")
        self.back_btn.hide()
        
        self.info_label.setText("Double-click on a category to see brands within it")
        
        # Get category data
        data = database.get_sales_by_category()
        
        self.data_table.setRowCount(0)
        self.data_table.setColumnCount(3)
        self.data_table.setHorizontalHeaderLabels(["Category", "Revenue", "Sales Count"])
        
        if data:
            for r, row in enumerate(data):
                self.data_table.insertRow(r)
                self.data_table.setItem(r, 0, QTableWidgetItem(row[0]))  # category
                self.data_table.setItem(r, 1, QTableWidgetItem(f"${row[1]:.2f}"))  # revenue
                self.data_table.setItem(r, 2, QTableWidgetItem(str(row[2])))  # sales count
        else:
            self.data_table.insertRow(0)
            self.data_table.setItem(0, 0, QTableWidgetItem("No sales data yet"))
            self.data_table.setSpan(0, 0, 1, 3)
        
        self.refresh_chart(data, "category")

    def show_brand_view(self, category=None):
        self.current_view = "brand"
        self.selected_category = category
        
        # Update button styles
        self.category_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")
        self.brand_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 10px;")
        
        if category:
            self.back_btn.show()
            self.info_label.setText(f"Showing brands in: {category}")
        else:
            self.back_btn.hide()
            self.info_label.setText("Showing all brands")
        
        # Get brand data
        data = database.get_sales_by_brand(category)
        
        self.data_table.setRowCount(0)
        self.data_table.setColumnCount(3)
        self.data_table.setHorizontalHeaderLabels(["Brand", "Revenue", "Sales Count"])
        
        if data:
            for r, row in enumerate(data):
                self.data_table.insertRow(r)
                self.data_table.setItem(r, 0, QTableWidgetItem(row[0]))  # brand
                self.data_table.setItem(r, 1, QTableWidgetItem(f"${row[1]:.2f}"))  # revenue
                self.data_table.setItem(r, 2, QTableWidgetItem(str(row[2])))  # sales count
        else:
            self.data_table.insertRow(0)
            self.data_table.setItem(0, 0, QTableWidgetItem("No sales data yet"))
            self.data_table.setSpan(0, 0, 1, 3)
        
        self.refresh_chart(data, "brand", category)

    def handle_table_click(self, row, col):
        """Handle double-click on table to drill down"""
        if self.current_view == "category":
            # Get the category name
            category_item = self.data_table.item(row, 0)
            if category_item:
                category = category_item.text()
                self.show_brand_view(category)

    def refresh_chart(self, data, view_type, category=None):
        if not MATPLOTLIB_AVAILABLE or not data:
            return
            
        self.figure.clear()
        
        labels = [row[0] for row in data]
        revenues = [row[1] for row in data]

        ax = self.figure.add_subplot(111)
        if view_type == "profit":
            colors = ['#2196F3', '#F44336', '#4CAF50'] # Blue, Red, Green
            bars = ax.bar(labels, revenues, color=colors)
            ax.set_title("Financial Performance: Revenue vs Cost vs Profit")
        else:
            bars = ax.bar(labels, revenues, color='#4CAF50')
            if view_type == "category":
                ax.set_title("Sales Revenue by Category")
            elif view_type == "worker":
                ax.set_title("Sales Performance by Worker")
            elif category:
                ax.set_title(f"Sales Revenue by Brand - {category}")
            else:
                ax.set_title("Sales Revenue by Brand")
            
        ax.set_ylabel("Revenue ($)")
        ax.tick_params(axis='x', rotation=45)
        
        # Value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'${height:.2f}',
                    ha='center', va='bottom', fontsize=8)

        self.figure.tight_layout()
        self.canvas.draw()

    def create_metrics_widget(self):
        widget = QWidget()
        layout = QHBoxLayout()
        
        # Get metrics
        store_id = auth.CURRENT_USER.get('store_id') if auth.CURRENT_USER else None
        revenue, sales, avg_sale, top_worker = database.get_key_metrics(store_id)
        profit_data = database.get_net_profit_data(store_id)
        
        metrics = [
            ("💰 Revenue", f"${revenue:.2f}", "#E3F2FD"),
            ("💵 Net Profit", f"${profit_data['profit']:.2f}", "#E8F5E9"),
            ("📊 Margin", f"{profit_data['margin']:.1f}%", "#FFF9C4"),
            ("🏆 Top Worker", top_worker, "#F3E5F5")
        ]
        
        for title, value, color in metrics:
            card = QFrame()
            card.setFrameShape(QFrame.StyledPanel)
            card.setStyleSheet(f"background-color: {color}; border-radius: 10px; padding: 10px;")
            card_layout = QVBoxLayout()
            
            t_label = QLabel(title)
            t_label.setStyleSheet("font-weight: bold; color: #555;")
            v_label = QLabel(value)
            v_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #000;")
            
            card_layout.addWidget(t_label)
            card_layout.addWidget(v_label)
            card.setLayout(card_layout)
            layout.addWidget(card)
            
        widget.setLayout(layout)
        return widget

    def show_worker_view(self):
        self.current_view = "worker"
        self.selected_category = None
        
        # Update button styles
        self.category_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")
        self.brand_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")
        self.worker_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 10px;")
        self.back_btn.hide()
        
        self.info_label.setText("Showing sales performance by worker")
        
        # Get worker data
        store_id = auth.CURRENT_USER.get('store_id') if auth.CURRENT_USER else None
        data = database.get_worker_performance(store_id)
        
        self.data_table.setRowCount(0)
        self.data_table.setColumnCount(3)
        self.data_table.setHorizontalHeaderLabels(["Worker", "Revenue", "Sales Count"])
        
        # Format for chart (name, revenue)
        chart_data = []
        if data:
            for r, row in enumerate(data):
                # row: (user_id, username, sales_count, total_revenue)
                self.data_table.insertRow(r)
                self.data_table.setItem(r, 0, QTableWidgetItem(row[1]))  # username
                self.data_table.setItem(r, 1, QTableWidgetItem(f"${row[3]:.2f}"))  # revenue
                self.data_table.setItem(r, 2, QTableWidgetItem(str(row[2])))  # sales count
                chart_data.append((row[1], row[3]))
        else:
            self.data_table.insertRow(0)
            self.data_table.setItem(0, 0, QTableWidgetItem("No sales data yet"))
            self.data_table.setSpan(0, 0, 1, 3)
        
        self.refresh_chart(chart_data, "worker")

    def show_profit_view(self):
        self.current_view = "profit"
        self.selected_category = None
        
        # Update button styles
        self.category_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")
        self.brand_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")
        self.worker_btn.setStyleSheet("background-color: #9E9E9E; color: white; padding: 10px;")
        self.profit_btn.setStyleSheet("background-color: #2196F3; color: white; font-weight: bold; padding: 10px;")
        self.back_btn.hide()
        
        self.info_label.setText("Showing Net Profit Comparison (Revenue vs Cost)")
        
        store_id = auth.CURRENT_USER.get('store_id') if auth.CURRENT_USER else None
        p_data = database.get_net_profit_data(store_id)
        
        self.data_table.setRowCount(0)
        self.data_table.setColumnCount(2)
        self.data_table.setHorizontalHeaderLabels(["Metric", "Value"])
        
        metrics = [
            ("Total Revenue", f"${p_data['revenue']:.2f}"),
            ("Total Cost", f"${p_data['cost']:.2f}"),
            ("Net Profit", f"${p_data['profit']:.2f}"),
            ("Profit Margin", f"{p_data['margin']:.2f}%")
        ]
        
        for r, (m, v) in enumerate(metrics):
            self.data_table.insertRow(r)
            self.data_table.setItem(r, 0, QTableWidgetItem(m))
            self.data_table.setItem(r, 1, QTableWidgetItem(v))
            
        # Chart: Revenue, Cost, Profit
        chart_data = [("Revenue", p_data['revenue']), ("Cost", p_data['cost']), ("Profit", p_data['profit'])]
        self.refresh_chart(chart_data, "profit")
