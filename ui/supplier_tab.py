from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QPushButton, QDialog, 
                             QFormLayout, QLineEdit, QMessageBox)
from PyQt5.QtCore import Qt
from logic import database

class SupplierTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Header
        header = QHBoxLayout()
        header.addWidget(QLabel("<h2>Supplier Management</h2>"))
        
        add_btn = QPushButton("➕ Add Supplier")
        add_btn.clicked.connect(self.add_supplier_dialog)
        add_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px; font-weight: bold;")
        header.addWidget(add_btn)
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.load_suppliers)
        header.addWidget(refresh_btn)
        
        layout.addLayout(header)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Contact", "Email", "Phone"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.setLayout(layout)
        self.load_suppliers()

    def load_suppliers(self):
        suppliers = database.get_suppliers()
        self.table.setRowCount(0)
        for r, row in enumerate(suppliers):
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(str(row[0])))
            self.table.setItem(r, 1, QTableWidgetItem(row[1]))
            self.table.setItem(r, 2, QTableWidgetItem(row[2]))
            self.table.setItem(r, 3, QTableWidgetItem(row[3]))
            self.table.setItem(r, 4, QTableWidgetItem(row[4]))

    def add_supplier_dialog(self):
        diag = QDialog(self)
        diag.setWindowTitle("Add New Supplier")
        form = QFormLayout(diag)
        
        name_in = QLineEdit()
        contact_in = QLineEdit()
        email_in = QLineEdit()
        phone_in = QLineEdit()
        address_in = QLineEdit()
        
        form.addRow("Company Name:", name_in)
        form.addRow("Contact Person:", contact_in)
        form.addRow("Email:", email_in)
        form.addRow("Phone:", phone_in)
        form.addRow("Address:", address_in)
        
        btn = QPushButton("Save Supplier")
        btn.clicked.connect(lambda: self.save_supplier(diag, name_in.text(), contact_in.text(), email_in.text(), phone_in.text(), address_in.text()))
        form.addRow(btn)
        
        diag.exec_()

    def save_supplier(self, diag, name, contact, email, phone, address):
        if not name or not contact:
            QMessageBox.warning(self, "Error", "Name and Contact Person are required!")
            return
            
        database.create_supplier(name, contact, email, phone, address)
        QMessageBox.information(self, "Success", f"Supplier {name} added!")
        diag.accept()
        self.load_suppliers()
