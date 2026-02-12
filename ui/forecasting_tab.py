from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from logic import database

class ForecastingTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Header
        header = QHBoxLayout()
        header.addWidget(QLabel("<h2>🔮 Demand Forecasting</h2>"))
        
        refresh_btn = QPushButton("🔄 Re-calculate Forecast")
        refresh_btn.clicked.connect(self.load_forecast)
        refresh_btn.setStyleSheet("background-color: #2196F3; color: white; padding: 10px; font-weight: bold;")
        header.addWidget(refresh_btn)
        
        layout.addLayout(header)
        
        info = QLabel("Burn Rate = Average units sold per day (last 30 days). Yellow highlights indicate stock depletion within 7 days.")
        info.setStyleSheet("color: #666; font-style: italic;")
        layout.addWidget(info)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Product", "Current Stock", "Daily Burn Rate", "Days Until Out"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_forecast()

    def load_forecast(self):
        forecast_data = database.get_demand_forecast()
        self.table.setRowCount(0)
        
        for r, row in enumerate(forecast_data):
            name, stock, burn_rate, days_left = row
            
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(name))
            self.table.setItem(r, 1, QTableWidgetItem(str(stock)))
            self.table.setItem(r, 2, QTableWidgetItem(str(burn_rate)))
            
            days_item = QTableWidgetItem(str(days_left) if days_left < 900 else "Infinite")
            
            # Highlight items running out soon (less than 7 days)
            if days_left <= 7:
                days_item.setBackground(QColor(255, 255, 200)) # Yellow
                days_item.setForeground(QColor(150, 100, 0))
            
            self.table.setItem(r, 3, days_item)
