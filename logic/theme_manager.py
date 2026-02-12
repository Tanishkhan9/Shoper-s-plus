from PyQt5.QtWidgets import QApplication

DARK_STYLESHEET = """
QMainWindow, QWidget#centralwidget {
    background-color: #121212;
    color: #E0E0E0;
}

QTabWidget::pane {
    border: 1px solid #333;
    background: rgba(40, 40, 40, 0.85);
    border-radius: 10px;
}

QTabBar::tab {
    background: #1E1E1E;
    color: #AAA;
    padding: 10px 20px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background: #2196F3;
    color: white;
    font-weight: bold;
}

QPushButton {
    background-color: #333;
    color: white;
    border-radius: 6px;
    padding: 8px 15px;
    border: 1px solid #444;
}

QPushButton:hover {
    background-color: #444;
}

QLineEdit, QComboBox, QSpinBox {
    background-color: rgba(60, 60, 60, 0.7);
    color: white;
    border: 1px solid #444;
    border-radius: 4px;
    padding: 5px;
}

QHeaderView::section {
    background-color: #1E1E1E;
    color: #2196F3;
    padding: 4px;
    border: 1px solid #333;
    font-weight: bold;
}

QTableWidget {
    background-color: #1E1E1E;
    color: #DDD;
    gridline-color: #333;
    border: none;
    alternate-background-color: #252525;
}

QLabel {
    color: #EEE;
}

QFrame#card {
    background-color: rgba(50, 50, 60, 0.8);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 12px;
}
"""

LIGHT_STYLESHEET = "" # Default system look or a custom light theme

def apply_dark_theme(app):
    app.setStyleSheet(DARK_STYLESHEET)

def apply_light_theme(app):
    app.setStyleSheet("")
