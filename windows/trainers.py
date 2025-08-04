from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                             QLineEdit, QTableWidget, QTableWidgetItem, QMessageBox,
                             QFormLayout, QGroupBox, QCheckBox, QHeaderView, QScrollArea)
from PyQt6.QtCore import Qt
from database import add_trainer, get_all_trainers, remove_trainer, reactivate_trainer

class TrainersWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout()
        layout.setSpacing(20)

        # Left side - Trainer input form
        left_layout = QVBoxLayout()
        
        # Create a scroll area for the form
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        
        form_container = QGroupBox("Add New Trainer")
        form_container.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        form_layout = QFormLayout(form_container)
        form_layout.setSpacing(10)
        
        self.name_input = QLineEdit()
        self.name_input.setMinimumHeight(30)
        form_layout.addRow("Name:", self.name_input)
        
        self.email_input = QLineEdit()
        self.email_input.setMinimumHeight(30)
        form_layout.addRow("Email:", self.email_input)
        
        self.phone_input = QLineEdit()
        self.phone_input.setMinimumHeight(30)
        form_layout.addRow("Phone:", self.phone_input)
        
        self.specialization_input = QLineEdit()
        self.specialization_input.setMinimumHeight(30)
        form_layout.addRow("Specialization:", self.specialization_input)

        # Buttons
        buttons_layout = QHBoxLayout()
        
        add_button = QPushButton("Add Trainer")
        add_button.setStyleSheet("background-color: #4CAF50;")
        add_button.clicked.connect(self.add_trainer)
        buttons_layout.addWidget(add_button)

        clear_button = QPushButton("Clear Form")
        clear_button.setStyleSheet("background-color: #FF9800;")
        clear_button.clicked.connect(self.clear_inputs)
        buttons_layout.addWidget(clear_button)
        
        form_layout.addRow(buttons_layout)
        
        back_button = QPushButton("Back to Home")
        back_button.setStyleSheet("background-color: #2196F3;")
        back_button.clicked.connect(self.main_window.show_home)
        form_layout.addRow(back_button)
        
        # Show inactive trainers checkbox
        self.show_inactive_checkbox = QCheckBox("Show Inactive Trainers")
        self.show_inactive_checkbox.toggled.connect(self.refresh_trainers)
        form_layout.addRow(self.show_inactive_checkbox)

        # Set the form container as the widget for the scroll area
        scroll_area.setWidget(form_container)
        
        left_layout.addWidget(scroll_area)
        
        layout.addLayout(left_layout, 1)

        # Right side - Trainers table
        table_container = QGroupBox("Trainer List")
        table_container.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        
        table_layout = QVBoxLayout(table_container)
        
        self.trainers_table = QTableWidget()
        self.trainers_table.setColumnCount(6)
        self.trainers_table.setHorizontalHeaderLabels(["ID", "Name", "Email", "Phone", "Specialization", "Status"])
        self.trainers_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.trainers_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.trainers_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table_layout.addWidget(self.trainers_table)

        # Action buttons
        action_layout = QHBoxLayout()
        
        refresh_button = QPushButton("Refresh")
        refresh_button.setStyleSheet("background-color: #2196F3;")
        refresh_button.clicked.connect(self.refresh_trainers)
        action_layout.addWidget(refresh_button)
        
        self.remove_button = QPushButton("Remove Trainer")
        self.remove_button.setStyleSheet("background-color: #F44336;")
        self.remove_button.clicked.connect(self.remove_trainer)
        action_layout.addWidget(self.remove_button)
        
        self.reactivate_button = QPushButton("Reactivate Trainer")
        self.reactivate_button.setStyleSheet("background-color: #4CAF50;")
        self.reactivate_button.clicked.connect(self.reactivate_trainer)
        self.reactivate_button.setEnabled(False)
        action_layout.addWidget(self.reactivate_button)
        
        table_layout.addLayout(action_layout)

        layout.addWidget(table_container, 2)

        self.setLayout(layout)
        self.refresh_trainers()
        
        # Connect selection change
        self.trainers_table.itemSelectionChanged.connect(self.on_selection_change)

    def add_trainer(self):
        name = self.name_input.text()
        email = self.email_input.text()
        phone = self.phone_input.text()
        specialization = self.specialization_input.text()
        
        if not name or not email or not phone or not specialization:
            QMessageBox.warning(self, "Input Error", "Please fill in all fields.")
            return
        
        add_trainer(name, email, phone, specialization)
        QMessageBox.information(self, "Success", f"Trainer {name} added successfully!")
        self.refresh_trainers()
        self.clear_inputs()

    def refresh_trainers(self):
        show_all = self.show_inactive_checkbox.isChecked()
        trainers = get_all_trainers(active_only=not show_all)
        
        self.trainers_table.setRowCount(len(trainers))
        for row, trainer in enumerate(trainers):
            for col in range(5):  # ID, Name, Email, Phone, Specialization
                item = QTableWidgetItem(str(trainer[col]))
                self.trainers_table.setItem(row, col, item)
            
            # Status column
            status = "Active" if trainer[5] == 1 else "Inactive"
            status_item = QTableWidgetItem(status)
            status_item.setForeground(Qt.GlobalColor.darkGreen if status == "Active" else Qt.GlobalColor.red)
            self.trainers_table.setItem(row, 5, status_item)
        
        self.on_selection_change()

    def clear_inputs(self):
        self.name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.specialization_input.clear()

    def remove_trainer(self):
        selected_rows = self.trainers_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select a trainer to remove.")
            return
        
        row = selected_rows[0].row()
        trainer_id = int(self.trainers_table.item(row, 0).text())
        trainer_name = self.trainers_table.item(row, 1).text()
        
        reply = QMessageBox.question(self, "Confirm Removal", 
                                    f"Are you sure you want to remove trainer {trainer_name}?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            remove_trainer(trainer_id)
            QMessageBox.information(self, "Success", f"Trainer {trainer_name} has been removed.")
            self.refresh_trainers()
    
    def reactivate_trainer(self):
        selected_rows = self.trainers_table.selectedItems()
        if not selected_rows:
            return
        
        row = selected_rows[0].row()
        trainer_id = int(self.trainers_table.item(row, 0).text())
        trainer_name = self.trainers_table.item(row, 1).text()
        
        reply = QMessageBox.question(self, "Confirm Reactivation", 
                                    f"Are you sure you want to reactivate trainer {trainer_name}?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            reactivate_trainer(trainer_id)
            QMessageBox.information(self, "Success", f"Trainer {trainer_name} has been reactivated.")
            self.refresh_trainers()
    
    def on_selection_change(self):
        selected_rows = self.trainers_table.selectedItems()
        if not selected_rows:
            self.remove_button.setEnabled(False)
            self.reactivate_button.setEnabled(False)
            return
        
        row = selected_rows[0].row()
        status = self.trainers_table.item(row, 5).text()
        
        self.remove_button.setEnabled(status == "Active")
        self.reactivate_button.setEnabled(status == "Inactive")

