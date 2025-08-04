from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QHBoxLayout
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt
from database import get_all_members, get_all_trainers, get_all_payments

class HomeWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)

        # Add a welcome message
        welcome_label = QLabel("Welcome to Gym Membership Manager")
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        welcome_label.setStyleSheet("color: #2E7D32;")
        layout.addWidget(welcome_label)

        # Add a gym image
        image_label = QLabel()
        pixmap = QPixmap("assets/gym_equipment.jpg")
        image_label.setPixmap(pixmap.scaled(500, 300, Qt.AspectRatioMode.KeepAspectRatio))
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(image_label)

        # Add summary statistics
        stats_container = QWidget()
        stats_container.setStyleSheet("""
            background-color: #E8F5E9;
            border-radius: 10px;
            padding: 15px;
        """)
        stats_layout = QVBoxLayout(stats_container)
        
        stats_title = QLabel("Gym Statistics")
        stats_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        stats_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        stats_layout.addWidget(stats_title)
        
        stats_label = QLabel(self.get_summary_stats())
        stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        stats_label.setFont(QFont("Arial", 12))
        stats_layout.addWidget(stats_label)
        
        layout.addWidget(stats_container)

        # Add navigation buttons in a grid
        buttons_layout = QHBoxLayout()
        
        # Members button
        members_button = QPushButton("Manage Members")
        members_button.setStyleSheet("""
            background-color: #2196F3;
            min-height: 50px;
        """)
        members_button.clicked.connect(self.main_window.show_members)
        buttons_layout.addWidget(members_button)

        # Trainers button
        trainers_button = QPushButton("Manage Trainers")
        trainers_button.setStyleSheet("""
            background-color: #FF9800;
            min-height: 50px;
        """)
        trainers_button.clicked.connect(self.main_window.show_trainers)
        buttons_layout.addWidget(trainers_button)

        # Payments button
        payments_button = QPushButton("Manage Payments")
        payments_button.setStyleSheet("""
            background-color: #4CAF50;
            min-height: 50px;
        """)
        payments_button.clicked.connect(self.main_window.show_payments)
        buttons_layout.addWidget(payments_button)
        
        # Diet Planner button
        diet_button = QPushButton("AI Diet Planner")
        diet_button.setStyleSheet("""
            background-color: #9C27B0;
            min-height: 50px;
        """)
        diet_button.clicked.connect(self.main_window.show_diet_planner)
        buttons_layout.addWidget(diet_button)

        layout.addLayout(buttons_layout)
        
        # Add footer
        footer = QLabel("© 2025 Gym Membership Manager - AI Enhanced")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: #757575; margin-top: 20px;")
        layout.addWidget(footer)

        self.setLayout(layout)

    def get_summary_stats(self):
        members = get_all_members()
        trainers = get_all_trainers()
        payments = get_all_payments()

        total_members = len(members)
        total_trainers = len(trainers)
        total_payments = len(payments)
        total_revenue = sum(payment[2] for payment in payments)
        avg_revenue = total_revenue / total_members if total_members > 0 else 0

        return f"""
        Total Members: {total_members}
        Total Trainers: {total_trainers}
        Total Payments: {total_payments}
        Total Revenue: ₹{total_revenue:.2f}
        Average Revenue per Member: ₹{avg_revenue:.2f}
        """

