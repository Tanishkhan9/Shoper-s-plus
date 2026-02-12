from PyQt5.QtWidgets import (
    QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox, 
    QStackedWidget, QWidget, QComboBox, QHBoxLayout
)
from PyQt5.QtCore import Qt
from logic import auth, database

class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - Sales Database")
        self.setGeometry(100, 100, 400, 500)
        
        self.stacked_widget = QStackedWidget()
        
        self.login_widget = self.create_login_widget()
        self.register_widget = self.create_register_widget()
        
        self.stacked_widget.addWidget(self.login_widget)
        self.stacked_widget.addWidget(self.register_widget)
        
        layout = QVBoxLayout()
        layout.addWidget(self.stacked_widget)
        self.setLayout(layout)

    def create_login_widget(self):
        widget = QWidget()
        layout = QVBoxLayout()

        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Username")
        
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password")
        self.pass_input.setEchoMode(QLineEdit.Password)

        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.handle_login)
        
        register_link = QPushButton("Create Account")
        register_link.setFlat(True)
        register_link.setStyleSheet("color: blue; text-decoration: underline;")
        register_link.setCursor(Qt.PointingHandCursor)
        register_link.clicked.connect(self.show_register)

        layout.addWidget(QLabel("<h2>Login</h2>"))
        layout.addWidget(QLabel("Username:"))
        layout.addWidget(self.user_input)
        layout.addWidget(QLabel("Password:"))
        layout.addWidget(self.pass_input)
        layout.addWidget(login_btn)
        layout.addWidget(register_link)
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget

    def create_register_widget(self):
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Email & OTP
        self.reg_email_input = QLineEdit()
        self.reg_email_input.setPlaceholderText("Email Address")
        
        self.send_otp_btn = QPushButton("Send OTP")
        self.send_otp_btn.clicked.connect(self.send_otp)
        
        email_layout = QHBoxLayout()
        email_layout.addWidget(self.reg_email_input)
        email_layout.addWidget(self.send_otp_btn)
        
        self.otp_input = QLineEdit()
        self.otp_input.setPlaceholderText("Enter OTP")
        
        # User Details
        self.reg_user_input = QLineEdit()
        self.reg_user_input.setPlaceholderText("Choose Username")
        
        self.reg_pass_input = QLineEdit()
        self.reg_pass_input.setPlaceholderText("Choose Password")
        self.reg_pass_input.setEchoMode(QLineEdit.Password)
        
        self.reg_confirm_input = QLineEdit()
        self.reg_confirm_input.setPlaceholderText("Confirm Password")
        self.reg_confirm_input.setEchoMode(QLineEdit.Password)
        
        # Role Selection
        self.role_combo = QComboBox()
        self.role_combo.addItems(["Customer", "Worker", "Manager", "Admin"])
        self.role_combo.currentIndexChanged.connect(self.on_role_changed)
        
        # Store/City (Dynamic)
        self.store_label = QLabel("Select Store:")
        self.store_combo = QComboBox()
        self.city_label = QLabel("Enter City:")
        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("City")
        
        # Initially hide both
        self.store_label.hide()
        self.store_combo.hide()
        self.city_label.hide()
        self.city_input.hide()
        
        # Load stores
        stores = database.fetch_stores()
        for store in stores:
            self.store_combo.addItem(f"{store[1]} ({store[2]})", userData=store[0])
        
        reg_btn = QPushButton("Register")
        reg_btn.clicked.connect(self.handle_register)
        
        back_btn = QPushButton("Back to Login")
        back_btn.setFlat(True)
        back_btn.clicked.connect(self.show_login)

        layout.addWidget(QLabel("<h2>Create Account</h2>"))
        layout.addWidget(QLabel("Email Verification:"))
        layout.addLayout(email_layout)
        layout.addWidget(self.otp_input)
        layout.addWidget(QLabel("Account Details:"))
        layout.addWidget(self.reg_user_input)
        layout.addWidget(self.reg_pass_input)
        layout.addWidget(self.reg_confirm_input)
        layout.addWidget(QLabel("Select Role:"))
        layout.addWidget(self.role_combo)
        layout.addWidget(self.store_label)
        layout.addWidget(self.store_combo)
        layout.addWidget(self.city_label)
        layout.addWidget(self.city_input)
        layout.addWidget(reg_btn)
        layout.addWidget(back_btn)
        layout.addStretch()

        widget.setLayout(layout)
        return widget

    def on_role_changed(self):
        role = self.role_combo.currentText().lower()
        if role in ['manager', 'worker']:
            self.store_label.show()
            self.store_combo.show()
            self.city_label.hide()
            self.city_input.hide()
        elif role == 'customer':
            self.store_label.hide()
            self.store_combo.hide()
            self.city_label.show()
            self.city_input.show()
        else:  # admin
            self.store_label.hide()
            self.store_combo.hide()
            self.city_label.hide()
            self.city_input.hide()

    def show_register(self):
        self.stacked_widget.setCurrentWidget(self.register_widget)
        self.on_role_changed()  # Update visibility
        
    def show_login(self):
        self.stacked_widget.setCurrentWidget(self.login_widget)

    def handle_login(self):
        username = self.user_input.text()
        password = self.pass_input.text()

        if auth.login(username, password):
            database.log_activity(auth.CURRENT_USER['id'], "Login", f"User logged in: {username}")
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Invalid username or password")

    def send_otp(self):
        email = self.reg_email_input.text()
        if not email:
            QMessageBox.warning(self, "Error", "Please enter valid email")
            return
        
        if auth.send_otp(email):
            QMessageBox.information(self, "OTP Sent", f"OTP sent to {email}. Check console.")
        else:
            QMessageBox.critical(self, "Error", "Failed to send OTP. This email might already be registered.")

    def handle_register(self):
        email = self.reg_email_input.text()
        otp = self.otp_input.text()
        username = self.reg_user_input.text()
        password = self.reg_pass_input.text()
        confirm = self.reg_confirm_input.text()
        role = self.role_combo.currentText().lower()
        
        if not all([email, otp, username, password, confirm]):
            QMessageBox.warning(self, "Error", "All fields are required")
            return
            
        if password != confirm:
            QMessageBox.warning(self, "Error", "Passwords do not match")
            return
            
        # Verify OTP
        if not auth.verify_otp(email, otp):
            QMessageBox.warning(self, "Error", "Invalid OTP")
            return

        # Get store_id or city based on role
        store_id = None
        city = None
        
        if role in ['manager', 'worker']:
            if self.store_combo.currentIndex() < 0:
                QMessageBox.warning(self, "Error", "Please select a store")
                return
            store_id = self.store_combo.currentData()
        elif role == 'customer':
            city = self.city_input.text()
            if not city:
                QMessageBox.warning(self, "Error", "Please enter your city")
                return

        try:
            if auth.register_user(username, password, email, role, store_id, city):
                database.log_activity(None, "Registration", f"New user: {username} ({role})")
                QMessageBox.information(self, "Success", f"Account created as {role.capitalize()}! Please login.")
                self.show_login()
            else:
                QMessageBox.warning(self, "Error", "Username or Email already exists")
        except ValueError as e:
            QMessageBox.warning(self, "Error", str(e))
