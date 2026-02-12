# 🚀 Shopper's Plus ERP System

**Shopper's Plus** is a professional, full-featured Sales and Inventory Management System (ERP-lite) built with Python and PyQt5. It provides a robust solution for small to medium-sized retail businesses to manage sales, track inventory, analyze performance, and forecast demand.

## ✨ Key Features

### 🔐 Advanced Authentication
- **Multi-Role Support**: Admin, Manager, Worker, and Customer roles with specific permissions.
- **Secure Security Protocols**: Strict email validation and password complexity requirements.
- **OTP Simulation**: Simulated OTP flow for secure registration.

### 📦 Inventory & Supplier Management
- **Product-Supplier Linking**: Relational database structure linking products to their respective suppliers.
- **Bulk Data Import**: Robust CSV import tool with case-insensitive header support and BOM handling.
- **Relational Data**: Track stock levels across multiple store locations.

### 📊 Analytics & Forecasting
- **Dynamic Dashboard**: Real-time sales charts and performance metrics.
- **Demand Forecasting**: AI-lite "Burn Rate" calculation to predict when products will run out of stock.
- **Profit Analysis**: Automatic calculation of revenue and net profit based on cost prices.
- **Commission Tracking**: Performance-based commission management for workers.

### 🕵️ Audit & Compliance
- **Activity Logs**: Every action (logins, sales, stock updates) is recorded in a secure audit trail.
- **Sales History**: Comprehensive filtering of sales records by date and store.

### 🎨 Modern UI/UX
- **Elegant Dark Theme**: A premium, modern interface designed for readability.
- **Interactive Data Tables**: Read-only tables to prevent accidental edits while maintaining quick data access.

## 🛠️ Tech Stack
- **Language**: Python 3.x
- **GUI Framework**: PyQt5
- **Database**: SQLite3
- **Visualizations**: Matplotlib (integrated into the dashboard)

## 🚀 Getting Started

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/Tanishkhan9/Shoper-s-plus.git
    cd Shoper-s-plus
    ```

2.  **Set up Virtual Environment**:
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install PyQt5 matplotlib
    ```

4.  **Run the Application**:
    ```bash
    python app.py
    ```

## 📝 License
Distributed under the MIT License. See `LICENSE` for more information.
