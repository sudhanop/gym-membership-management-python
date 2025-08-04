import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PyQt6.QtGui import QIcon
from database import create_tables, check_and_add_initial_data
from windows.home import HomeWindow
from windows.members import MembersWindow
from windows.trainers import TrainersWindow
from windows.payments import PaymentsWindow
from windows.diet_planner import DietPlannerWindow

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gym Membership Manager")
        self.setWindowIcon(QIcon("assets/icon.png"))
        self.setGeometry(100, 100, 1200, 700)
        self.setMinimumSize(1000, 600)  # Add minimum size to prevent UI elements from being too small
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border-radius: 5px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QLabel {
                color: #333;
            }
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            QLineEdit, QDateEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                padding: 6px;
                border: 1px solid #ddd;
                border-radius: 4px;
                min-height: 25px;
                color: #333;
                background-color: white;
            }
            QGroupBox {
                color: #333;
            }
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            QTabBar::tab {
                background-color: #f0f0f0;
                color: #333;
                border: 1px solid #ddd;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                padding: 8px 12px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #4CAF50;
                color: white;
            }
        """)

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        self.home_window = HomeWindow(self)
        self.members_window = MembersWindow(self)
        self.trainers_window = TrainersWindow(self)
        self.payments_window = PaymentsWindow(self)
        self.diet_planner_window = DietPlannerWindow(self)

        self.stacked_widget.addWidget(self.home_window)
        self.stacked_widget.addWidget(self.members_window)
        self.stacked_widget.addWidget(self.trainers_window)
        self.stacked_widget.addWidget(self.payments_window)
        self.stacked_widget.addWidget(self.diet_planner_window)

        self.show_home()

    def show_home(self):
        self.stacked_widget.setCurrentWidget(self.home_window)

    def show_members(self):
        self.members_window.refresh_members()
        self.stacked_widget.setCurrentWidget(self.members_window)

    def show_trainers(self):
        self.trainers_window.refresh_trainers()
        self.stacked_widget.setCurrentWidget(self.trainers_window)

    def show_payments(self):
        self.payments_window.refresh_payments()
        self.stacked_widget.setCurrentWidget(self.payments_window)
        
    def show_diet_planner(self):
        self.stacked_widget.setCurrentWidget(self.diet_planner_window)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    create_tables()
    check_and_add_initial_data()
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

