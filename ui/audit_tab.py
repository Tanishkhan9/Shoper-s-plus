from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton, QLineEdit)
from PyQt5.QtCore import Qt
from logic import database

class AuditTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Header
        header = QHBoxLayout()
        header.addWidget(QLabel("<h2>🕵️ Activity Logs (Audit Trail)</h2>"))
        
        self.search_in = QLineEdit()
        self.search_in.setPlaceholderText("Search logs (user, action)...")
        self.search_in.textChanged.connect(self.load_logs)
        header.addWidget(self.search_in)
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.load_logs)
        header.addWidget(refresh_btn)
        
        layout.addLayout(header)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Timestamp", "User", "Role", "Action", "Details"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_logs()

    def load_logs(self):
        logs = database.get_audit_logs(limit=200)
        search_text = self.search_in.text().lower()
        
        self.table.setRowCount(0)
        row_idx = 0
        for log in logs:
            # log: (timestamp, username, role, action, details)
            ts, user, role, action, details = log
            user = user if user else "System"
            role = role if role else "N/A"
            
            # Simple search filter
            if search_text and search_text not in str(user).lower() and search_text not in str(action).lower():
                continue
                
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(ts)))
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(user)))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(role)))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(action)))
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(details)))
            row_idx += 1
