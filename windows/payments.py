from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                             QLineEdit, QTableWidget, QTableWidgetItem, QComboBox, QDateEdit,
                             QFormLayout, QGroupBox, QHeaderView, QMessageBox, QScrollArea)
from PyQt6.QtCore import QDate, Qt
from database import add_payment, get_all_payments, get_all_members, DEFAULT_MONTHLY_FEE, REFERRAL_DISCOUNT

class PaymentsWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout()
        layout.setSpacing(20)

        # Left side - Payment input form
        left_layout = QVBoxLayout()
        
        # Create a scroll area for the form
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        
        form_container = QGroupBox("Add New Payment")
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
        
        self.member_combo = QComboBox()
        self.member_combo.setMinimumHeight(30)
        self.populate_member_combo()
        self.member_combo.currentIndexChanged.connect(self.update_payment_amount)
        form_layout.addRow("Member:", self.member_combo)
        
        self.amount_input = QLineEdit()
        self.amount_input.setText(str(DEFAULT_MONTHLY_FEE))
        self.amount_input.setMinimumHeight(30)
        form_layout.addRow("Amount (₹):", self.amount_input)
        
        self.payment_date_input = QDateEdit()
        self.payment_date_input.setDate(QDate.currentDate())
        self.payment_date_input.setMinimumHeight(30)
        form_layout.addRow("Payment Date:", self.payment_date_input)
        
        self.discount_label = QLabel("No discount applied")
        self.discount_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
        form_layout.addRow("Discount:", self.discount_label)

        # Buttons
        buttons_layout = QHBoxLayout()
        
        add_button = QPushButton("Add Payment")
        add_button.setStyleSheet("background-color: #4CAF50;")
        add_button.clicked.connect(self.add_payment)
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
        
        # Payment info
        info_label = QLabel("""
        <b>Payment Information:</b><br>
        • Standard monthly fee: ₹1000<br>
        • Referral discount: 10%<br>
        • Payment is required for each membership period
        """)
        info_label.setStyleSheet("background-color: #E8F5E9; padding: 10px; border-radius: 5px;")
        form_layout.addRow(info_label)

        # Set the form container as the widget for the scroll area
        scroll_area.setWidget(form_container)
        
        left_layout.addWidget(scroll_area)
        
        layout.addLayout(left_layout, 1)

        # Right side - Payments table
        table_container = QGroupBox("Payment History")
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
        
        self.payments_table = QTableWidget()
        self.payments_table.setColumnCount(6)
        self.payments_table.setHorizontalHeaderLabels(["ID", "Member ID", "Amount", "Date", "Member Name", "Discount"])
        self.payments_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.payments_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.payments_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table_layout.addWidget(self.payments_table)

        refresh_button = QPushButton("Refresh")
        refresh_button.setStyleSheet("background-color: #2196F3;")
        refresh_button.clicked.connect(self.refresh_payments)
        table_layout.addWidget(refresh_button)

        layout.addWidget(table_container, 2)

        self.setLayout(layout)
        self.refresh_payments()

    def populate_member_combo(self):
        members = get_all_members()
        self.member_combo.clear()
        for member in members:
            self.member_combo.addItem(f"{member[1]} (ID: {member[0]})", member[0])

    def update_payment_amount(self):
        # Check if the selected member was referred by someone
        member_id = self.member_combo.currentData()
        if member_id is None:
            return
        
        members = get_all_members()
        for member in members:
            if member[0] == member_id and member[6] is not None:  # member[6] is referred_by
                # Apply discount
                discount_amount = DEFAULT_MONTHLY_FEE * REFERRAL_DISCOUNT
                discounted_price = DEFAULT_MONTHLY_FEE - discount_amount
                self.amount_input.setText(str(discounted_price))
                self.discount_label.setText(f"Referral discount: ₹{discount_amount:.2f}")
                return
        
        # No discount
        self.amount_input.setText(str(DEFAULT_MONTHLY_FEE))
        self.discount_label.setText("No discount applied")

    def add_payment(self):
        member_id = self.member_combo.currentData()
        
        try:
            amount = float(self.amount_input.text())
        except ValueError:
            QMessageBox.warning(self, "Input Error", "Please enter a valid amount.")
            return
        
        payment_date = self.payment_date_input.date().toString("yyyy-MM-dd")
        
        # Calculate discount
        discount = 0
        if amount < DEFAULT_MONTHLY_FEE:
            discount = DEFAULT_MONTHLY_FEE - amount
        
        add_payment(member_id, amount, payment_date, discount)
        QMessageBox.information(self, "Success", "Payment added successfully!")
        self.refresh_payments()
        self.clear_inputs()

    def refresh_payments(self):
        payments = get_all_payments()
        self.payments_table.setRowCount(len(payments))
        for row, payment in enumerate(payments):
            for col, value in enumerate(payment):
                item = QTableWidgetItem(str(value))
                if col == 2:  # Amount column
                    item = QTableWidgetItem(f"₹{value:.2f}")
                elif col == 5:  # Discount column
                    item = QTableWidgetItem(f"₹{value:.2f}")
                    if value > 0:
                        item.setForeground(Qt.GlobalColor.darkGreen)
                self.payments_table.setItem(row, col, item)

    def clear_inputs(self):
        if self.member_combo.count() > 0:
            self.member_combo.setCurrentIndex(0)
        self.amount_input.setText(str(DEFAULT_MONTHLY_FEE))
        self.payment_date_input.setDate(QDate.currentDate())
        self.discount_label.setText("No discount applied")

