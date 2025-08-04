from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                             QLineEdit, QTableWidget, QTableWidgetItem, QMessageBox, QDateEdit,
                             QComboBox, QSpinBox, QDoubleSpinBox, QFormLayout, QGroupBox,
                             QScrollArea)
from PyQt6.QtCore import Qt, QDate
from database import (add_member, get_all_members, get_expired_memberships, 
                     get_member_by_id, update_member_metrics)

class MembersWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout()
        layout.setSpacing(20)

        # Left side - Member input form
        left_layout = QVBoxLayout()
        
        # Create a scroll area for the form
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        
        form_container = QGroupBox("Add New Member")
        form_container.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: white;
                color: #333;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #333;
            }
            QLabel {
                color: #333;
            }
        """)
        form_layout = QFormLayout(form_container)
        form_layout.setSpacing(10)
        
        name_label = QLabel("Name:")
        name_label.setStyleSheet("color: #333;")
        self.name_input = QLineEdit()
        self.name_input.setMinimumHeight(30)
        self.name_input.setStyleSheet("color: #333; background-color: white;")
        form_layout.addRow(name_label, self.name_input)
        
        email_label = QLabel("Email:")
        email_label.setStyleSheet("color: #333;")
        self.email_input = QLineEdit()
        self.email_input.setMinimumHeight(30)
        self.email_input.setStyleSheet("color: #333; background-color: white;")
        form_layout.addRow(email_label, self.email_input)
        
        phone_label = QLabel("Phone:")
        phone_label.setStyleSheet("color: #333;")
        self.phone_input = QLineEdit()
        self.phone_input.setMinimumHeight(30)
        self.phone_input.setStyleSheet("color: #333; background-color: white;")
        form_layout.addRow(phone_label, self.phone_input)
        
        join_date_label = QLabel("Join Date:")
        join_date_label.setStyleSheet("color: #333;")
        self.join_date_input = QDateEdit()
        self.join_date_input.setDate(QDate.currentDate())
        self.join_date_input.setMinimumHeight(30)
        self.join_date_input.setStyleSheet("color: #333; background-color: white;")
        form_layout.addRow(join_date_label, self.join_date_input)
        
        duration_label = QLabel("Membership Duration (months):")
        duration_label.setStyleSheet("color: #333;")
        self.duration_input = QSpinBox()
        self.duration_input.setRange(1, 36)
        self.duration_input.setValue(1)
        self.duration_input.setMinimumHeight(30)
        self.duration_input.setStyleSheet("color: #333; background-color: white;")
        form_layout.addRow(duration_label, self.duration_input)
        
        # Referral section
        referrer_label = QLabel("Referred By:")
        referrer_label.setStyleSheet("color: #333;")
        self.referrer_combo = QComboBox()
        self.referrer_combo.addItem("None", None)
        self.referrer_combo.setMinimumHeight(30)
        self.referrer_combo.setStyleSheet("color: #333; background-color: white;")
        form_layout.addRow(referrer_label, self.referrer_combo)
        
        # Physical metrics
        metrics_group = QGroupBox("Physical Metrics (Optional)")
        metrics_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding: 15px;
                background-color: white;
                color: #333;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #333;
            }
            QLabel {
                color: #333;
            }
        """)
        metrics_layout = QFormLayout(metrics_group)
        
        height_label = QLabel("Height:")
        height_label.setStyleSheet("color: #333;")
        self.height_input = QDoubleSpinBox()
        self.height_input.setRange(100, 220)
        self.height_input.setValue(170)
        self.height_input.setSuffix(" cm")
        self.height_input.setMinimumHeight(30)
        self.height_input.setStyleSheet("color: #333; background-color: white;")
        metrics_layout.addRow(height_label, self.height_input)
        
        weight_label = QLabel("Weight:")
        weight_label.setStyleSheet("color: #333;")
        self.weight_input = QDoubleSpinBox()
        self.weight_input.setRange(30, 200)
        self.weight_input.setValue(70)
        self.weight_input.setSuffix(" kg")
        self.weight_input.setMinimumHeight(30)
        self.weight_input.setStyleSheet("color: #333; background-color: white;")
        metrics_layout.addRow(weight_label, self.weight_input)
        
        age_label = QLabel("Age:")
        age_label.setStyleSheet("color: #333;")
        self.age_input = QSpinBox()
        self.age_input.setRange(16, 80)
        self.age_input.setValue(30)
        self.age_input.setMinimumHeight(30)
        self.age_input.setStyleSheet("color: #333; background-color: white;")
        metrics_layout.addRow(age_label, self.age_input)
        
        target_label = QLabel("Target Weight:")
        target_label.setStyleSheet("color: #333;")
        self.target_weight_input = QDoubleSpinBox()
        self.target_weight_input.setRange(30, 200)
        self.target_weight_input.setValue(70)
        self.target_weight_input.setSuffix(" kg")
        self.target_weight_input.setMinimumHeight(30)
        self.target_weight_input.setStyleSheet("color: #333; background-color: white;")
        metrics_layout.addRow(target_label, self.target_weight_input)
        
        form_layout.addRow(metrics_group)

        # Buttons
        buttons_layout = QHBoxLayout()
        
        add_button = QPushButton("Add Member")
        add_button.setStyleSheet("background-color: #4CAF50; color: white;")
        add_button.clicked.connect(self.add_member)
        buttons_layout.addWidget(add_button)

        clear_button = QPushButton("Clear Form")
        clear_button.setStyleSheet("background-color: #FF9800; color: white;")
        clear_button.clicked.connect(self.clear_inputs)
        buttons_layout.addWidget(clear_button)
        
        form_layout.addRow(buttons_layout)
        
        back_button = QPushButton("Back to Home")
        back_button.setStyleSheet("background-color: #2196F3; color: white;")
        back_button.clicked.connect(self.main_window.show_home)
        form_layout.addRow(back_button)

        # Set the form container as the widget for the scroll area
        scroll_area.setWidget(form_container)
        
        left_layout.addWidget(scroll_area)
        
        layout.addLayout(left_layout, 1)

        # Right side - Members table
        table_container = QGroupBox("Member List")
        table_container.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: white;
                color: #333;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #333;
            }
        """)
        
        table_layout = QVBoxLayout(table_container)
        
        self.members_table = QTableWidget()
        self.members_table.setColumnCount(11)
        self.members_table.setHorizontalHeaderLabels([
            "ID", "Name", "Email", "Phone", "Join Date", "Expiry Date", 
            "Referred By", "Height", "Weight", "Age", "Target Weight"
        ])
        self.members_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.members_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.members_table.setStyleSheet("color: #333; background-color: white;")
        table_layout.addWidget(self.members_table)

        refresh_button = QPushButton("Refresh")
        refresh_button.setStyleSheet("background-color: #2196F3; color: white;")
        refresh_button.clicked.connect(self.refresh_members)
        table_layout.addWidget(refresh_button)

        layout.addWidget(table_container, 2)

        self.setLayout(layout)
        self.refresh_members()
        self.populate_referrer_combo()

    def add_member(self):
        name = self.name_input.text()
        email = self.email_input.text()
        phone = self.phone_input.text()
        join_date = self.join_date_input.date().toString("yyyy-MM-dd")
        duration = self.duration_input.value()
        referred_by = self.referrer_combo.currentData()
        
        height = self.height_input.value()
        weight = self.weight_input.value()
        age = self.age_input.value()
        target_weight = self.target_weight_input.value()
        
        if not name or not email or not phone:
            QMessageBox.warning(self, "Input Error", "Please fill in all required fields.")
            return
        
        add_member(name, email, phone, join_date, duration, referred_by, 
                  height, weight, age, target_weight)
        
        QMessageBox.information(self, "Success", f"Member {name} added successfully!")
        self.refresh_members()
        self.populate_referrer_combo()
        self.clear_inputs()

    def refresh_members(self):
        members = get_all_members()
        self.members_table.setRowCount(len(members))
        for row, member in enumerate(members):
            for col, value in enumerate(member):
                item = QTableWidgetItem(str(value) if value is not None else "")
                self.members_table.setItem(row, col, item)
        
        # Resize columns to content
        self.members_table.resizeColumnsToContents()
        self.check_expired_memberships()

    def clear_inputs(self):
        self.name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.join_date_input.setDate(QDate.currentDate())
        self.duration_input.setValue(1)
        self.referrer_combo.setCurrentIndex(0)
        self.height_input.setValue(170)
        self.weight_input.setValue(70)
        self.age_input.setValue(30)
        self.target_weight_input.setValue(70)

    def check_expired_memberships(self):
        expired_members = get_expired_memberships()
        if expired_members:
            message = "The following memberships have expired:\n\n"
            for member in expired_members:
                message += f"{member[1]} (ID: {member[0]})\n"
            QMessageBox.warning(self, "Expired Memberships", message)
    
    def populate_referrer_combo(self):
        current_index = self.referrer_combo.currentIndex()
        self.referrer_combo.clear()
        self.referrer_combo.addItem("None", None)
        
        members = get_all_members()
        for member in members:
            self.referrer_combo.addItem(f"{member[1]} (ID: {member[0]})", member[0])
        
        if current_index >= 0 and current_index < self.referrer_combo.count():
            self.referrer_combo.setCurrentIndex(current_index)

