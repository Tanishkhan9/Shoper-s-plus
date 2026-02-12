import sys
from PyQt5.QtWidgets import QApplication, QDialog
from ui.main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Load theme
    from logic import theme_manager
    theme_manager.apply_dark_theme(app)

    # Initialize DB and Admin
    from logic import database, auth
    database.create_tables()
    database.insert_sample_stores_inventory()
    auth.init_admin()

    # Login
    from ui.login import LoginWindow
    login = LoginWindow()
    if login.exec_() == QDialog.Accepted:
        window = MainWindow()
        window.show()
        sys.exit(app.exec_())
    else:
        sys.exit(0)
