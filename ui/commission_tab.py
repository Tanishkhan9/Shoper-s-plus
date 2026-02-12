from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton, QInputDialog, QMessageBox)
from PyQt5.QtCore import Qt
from logic import database, auth

class CommissionTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Header
        header = QHBoxLayout()
        header.addWidget(QLabel("<h2>Worker Performance & Commissions</h2>"))
        
        refresh_btn = QPushButton("Refresh Data")
        refresh_btn.clicked.connect(self.load_data)
        refresh_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 5px;")
        header.addWidget(refresh_btn)
        layout.addLayout(header)
        
        info_label = QLabel("Double-click a row to update commission rate for that worker.")
        info_label.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(info_label)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Worker Name", "Total Sales", "Revenue", "Commission"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.cellDoubleClicked.connect(self.update_rate)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_data()

    def load_data(self):
        # Get store_id if manager
        store_id = auth.CURRENT_USER.get('store_id') if auth.CURRENT_USER else None
        
        # Get worker performance
        performance = database.get_worker_performance(store_id)
        
        self.table.setRowCount(0)
        for r, row in enumerate(performance):
            user_id = row[0]
            username = row[1]
            sales_count = row[2]
            revenue = row[3]
            
            # Calculate commission with current rate
            _, rate, commission = database.calculate_commission(user_id)
            
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(str(user_id)))
            self.table.setItem(r, 1, QTableWidgetItem(username))
            self.table.setItem(r, 2, QTableWidgetItem(str(sales_count)))
            self.table.setItem(r, 3, QTableWidgetItem(f"${revenue:.2f}"))
            self.table.setItem(r, 4, QTableWidgetItem(f"${commission:.2f} ({rate}%)"))

    def update_rate(self, row, col):
        user_id = int(self.table.item(row, 0).text())
        username = self.table.item(row, 1).text()
        
        current_rate = database.get_commission_rate(user_id)
        
        new_rate, ok = QInputDialog.getDouble(self, "Update Commission Rate", 
                                            f"New commission rate for {username} (%):", 
                                            current_rate, 0, 100, 1)
        if ok:
            database.set_commission_rate(user_id, new_rate)
            QMessageBox.information(self, "Success", f"Commission rate for {username} updated to {new_rate}%")
            self.load_data()
