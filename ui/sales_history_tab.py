from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton, QDateEdit, QComboBox)
from PyQt5.QtCore import Qt, QDate
from logic import database, auth

class SalesHistoryTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Header
        layout.addWidget(QLabel("<h2>Sales History & Records</h2>"))
        
        # Filters
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel("From:"))
        self.from_date = QDateEdit(QDate.currentDate().addMonths(-1))
        self.from_date.setCalendarPopup(True)
        filter_layout.addWidget(self.from_date)
        
        filter_layout.addWidget(QLabel("To:"))
        self.to_date = QDateEdit(QDate.currentDate())
        self.to_date.setCalendarPopup(True)
        filter_layout.addWidget(self.to_date)
        
        search_btn = QPushButton("🔍 Filter")
        search_btn.clicked.connect(self.load_history)
        search_btn.setStyleSheet("background-color: #2196F3; color: white; padding: 5px;")
        filter_layout.addWidget(search_btn)
        
        filter_layout.addStretch()
        layout.addLayout(filter_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Date", "Worker", "Product", "Store", "Qty", "Total"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_history()

    def load_history(self):
        start = self.from_date.date().toString("yyyy-MM-dd") + " 00:00:00"
        end = self.to_date.date().toString("yyyy-MM-dd") + " 23:59:59"
        
        store_id = auth.CURRENT_USER.get('store_id') if auth.CURRENT_USER else None
        
        history = database.get_sales_history(store_id=store_id, start_date=start, end_date=end)
        
        self.table.setRowCount(0)
        for r, row in enumerate(history):
            # row: (sale_date, username, product_name, store_name, quantity, total_price)
            self.table.insertRow(r)
            for c, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                if c == 5: # Total price
                    item.setText(f"${val:.2f}")
                self.table.setItem(r, c, item)
