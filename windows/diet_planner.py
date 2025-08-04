from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                             QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit, QFormLayout, 
                             QGroupBox, QMessageBox, QDateEdit, QTabWidget, QScrollArea)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from database import (get_all_members, get_member_by_id, update_member_metrics, 
                     generate_diet_plan, add_diet_plan, get_diet_plans_for_member)

class DietPlannerWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        # Main layout
        layout = QVBoxLayout()
        layout.setSpacing(20)

        # Header section with purple background
        header_widget = QWidget()
        header_widget.setStyleSheet("background-color: #9C27B0; border-radius: 8px; margin-bottom: 10px;")
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("AI Diet Planner")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: white;")
        header_layout.addWidget(title_label)
        
        # Subtitle
        subtitle_label = QLabel("Create personalized diet plans and track progress")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet("color: white;")
        header_layout.addWidget(subtitle_label)
        
        layout.addWidget(header_widget)
        
        # Content area with white background
        content_widget = QWidget()
        content_widget.setStyleSheet("background-color: white; color: #333;")
        content_layout = QVBoxLayout(content_widget)
        
        # Tabs
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #f0f0f0;
                border: 1px solid #ddd;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                padding: 8px 12px;
                margin-right: 2px;
                color: #333;
            }
            QTabBar::tab:selected {
                background-color: #9C27B0;
                color: white;
            }
        """)
        
        # Create Diet Plan Tab
        create_plan_tab = QWidget()
        create_plan_layout = QHBoxLayout(create_plan_tab)
        create_plan_layout.setContentsMargins(0, 10, 0, 0)
        
        # Left side - Form
        form_scroll = QScrollArea()
        form_scroll.setWidgetResizable(True)
        form_scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        form_scroll.setStyleSheet("background-color: #f5f5f5;")
        
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setSpacing(15)
        
        # Member selection
        member_group = QGroupBox("Select Member")
        member_group.setStyleSheet("""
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
        """)
        member_layout = QFormLayout(member_group)
        member_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        
        self.member_combo = QComboBox()
        self.member_combo.setMinimumHeight(30)
        self.member_combo.setStyleSheet("color: #333; background-color: white;")
        self.populate_member_combo()
        self.member_combo.currentIndexChanged.connect(self.load_member_metrics)
        member_layout.addRow(QLabel("Member:"), self.member_combo)
        
        form_layout.addWidget(member_group)
        
        # Physical metrics
        metrics_group = QGroupBox("Physical Metrics")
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
        metrics_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        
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
        
        form_layout.addWidget(metrics_group)
        
        # Plan settings
        settings_group = QGroupBox("Plan Settings")
        settings_group.setStyleSheet("""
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
        settings_layout = QFormLayout(settings_group)
        settings_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        
        plan_type_label = QLabel("Plan Type:")
        plan_type_label.setStyleSheet("color: #333;")
        self.plan_type_combo = QComboBox()
        self.plan_type_combo.addItems(["Weight Loss", "Weight Gain"])
        self.plan_type_combo.setMinimumHeight(30)
        self.plan_type_combo.setStyleSheet("color: #333; background-color: white;")
        settings_layout.addRow(plan_type_label, self.plan_type_combo)
        
        start_date_label = QLabel("Start Date:")
        start_date_label.setStyleSheet("color: #333;")
        self.start_date_input = QDateEdit()
        self.start_date_input.setDate(QDate.currentDate())
        self.start_date_input.setMinimumHeight(30)
        self.start_date_input.setStyleSheet("color: #333; background-color: white;")
        settings_layout.addRow(start_date_label, self.start_date_input)
        
        duration_label = QLabel("Duration:")
        duration_label.setStyleSheet("color: #333;")
        self.duration_input = QSpinBox()
        self.duration_input.setRange(7, 90)
        self.duration_input.setValue(30)
        self.duration_input.setSuffix(" days")
        self.duration_input.setMinimumHeight(30)
        self.duration_input.setStyleSheet("color: #333; background-color: white;")
        settings_layout.addRow(duration_label, self.duration_input)
        
        form_layout.addWidget(settings_group)
        
        # Buttons
        actions_group = QGroupBox("Actions")
        actions_group.setStyleSheet("""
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
        """)
        actions_layout = QVBoxLayout(actions_group)
        
        generate_button = QPushButton("Generate Diet Plan")
        generate_button.setStyleSheet("""
            background-color: #9C27B0;
            color: white;
            padding: 10px;
            font-weight: bold;
            border-radius: 5px;
            min-height: 40px;
        """)
        generate_button.clicked.connect(self.generate_diet_plan)
        actions_layout.addWidget(generate_button)
        
        save_button = QPushButton("Save Plan")
        save_button.setStyleSheet("""
            background-color: #4CAF50;
            color: white;
            padding: 10px;
            font-weight: bold;
            border-radius: 5px;
            min-height: 40px;
        """)
        save_button.clicked.connect(self.save_diet_plan)
        actions_layout.addWidget(save_button)
        
        update_metrics_button = QPushButton("Update Metrics")
        update_metrics_button.setStyleSheet("""
            background-color: #FF9800;
            color: white;
            padding: 10px;
            font-weight: bold;
            border-radius: 5px;
            min-height: 40px;
        """)
        update_metrics_button.clicked.connect(self.update_member_metrics)
        actions_layout.addWidget(update_metrics_button)
        
        form_layout.addWidget(actions_group)
        
        # Set the form widget to the scroll area
        form_scroll.setWidget(form_widget)
        create_plan_layout.addWidget(form_scroll, 1)
        
        # Right side - Preview
        preview_group = QGroupBox("Diet Plan Preview")
        preview_group.setStyleSheet("""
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
        """)
        preview_layout = QVBoxLayout(preview_group)
        
        self.plan_preview = QTextEdit()
        self.plan_preview.setReadOnly(True)
        self.plan_preview.setStyleSheet("""
            QTextEdit {
                font-family: monospace;
                line-height: 1.5;
                background-color: #f9f9f9;
                color: #333;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 10px;
                min-height: 400px;
            }
        """)
        preview_layout.addWidget(self.plan_preview)
        
        create_plan_layout.addWidget(preview_group, 1)
        
        # View Plans Tab
        view_plans_tab = QWidget()
        view_plans_layout = QVBoxLayout(view_plans_tab)
        view_plans_layout.setContentsMargins(10, 10, 10, 10)
        
        # Member selection for viewing plans
        view_form_container = QWidget()
        view_form_container.setStyleSheet("background-color: white; border-radius: 5px; padding: 10px;")
        view_form_layout = QFormLayout(view_form_container)
        
        view_member_label = QLabel("Select Member:")
        view_member_label.setStyleSheet("color: #333; font-weight: bold;")
        self.view_member_combo = QComboBox()
        self.view_member_combo.setMinimumHeight(30)
        self.view_member_combo.setStyleSheet("color: #333; background-color: white;")
        self.populate_member_combo(self.view_member_combo)
        self.view_member_combo.currentIndexChanged.connect(self.load_member_plans)
        view_form_layout.addRow(view_member_label, self.view_member_combo)
        
        view_plans_layout.addWidget(view_form_container)
        
        # Plans list
        plans_container = QGroupBox("Diet Plan History")
        plans_container.setStyleSheet("""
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
        """)
        plans_container_layout = QVBoxLayout(plans_container)
        
        self.plans_list = QTextEdit()
        self.plans_list.setReadOnly(True)
        self.plans_list.setStyleSheet("""
            QTextEdit {
                font-family: monospace;
                line-height: 1.5;
                background-color: #f9f9f9;
                color: #333;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 10px;
                min-height: 400px;
            }
        """)
        plans_container_layout.addWidget(self.plans_list)
        
        view_plans_layout.addWidget(plans_container)
        
        # Add tabs
        tabs.addTab(create_plan_tab, "Create Diet Plan")
        tabs.addTab(view_plans_tab, "View Diet History")
        
        content_layout.addWidget(tabs)
        
        # Back button
        back_button = QPushButton("Back to Home")
        back_button.setStyleSheet("""
            background-color: #2196F3;
            color: white;
            padding: 10px;
            font-weight: bold;
            border-radius: 5px;
            min-height: 40px;
            margin-top: 10px;
        """)
        back_button.clicked.connect(self.main_window.show_home)
        content_layout.addWidget(back_button)
        
        layout.addWidget(content_widget)
        
        self.setLayout(layout)
        self.setStyleSheet("background-color: #f0f0f0;")

    def populate_member_combo(self, combo_box=None):
        if combo_box is None:
            combo_box = self.member_combo
            
        members = get_all_members()
        combo_box.clear()
        for member in members:
            combo_box.addItem(f"{member[1]} (ID: {member[0]})", member[0])

    def load_member_metrics(self):
        member_id = self.member_combo.currentData()
        if member_id is None:
            return
        
        member = get_member_by_id(member_id)
        if member:
            # Set metrics if available
            if member[7]:  # Height
                self.height_input.setValue(member[7])
            if member[8]:  # Weight
                self.weight_input.setValue(member[8])
            if member[9]:  # Age
                self.age_input.setValue(member[9])
            if member[10]:  # Target weight
                self.target_weight_input.setValue(member[10])
                
            # Set plan type based on target weight vs current weight
            if member[8] and member[10]:
                if member[10] < member[8]:
                    self.plan_type_combo.setCurrentText("Weight Loss")
                else:
                    self.plan_type_combo.setCurrentText("Weight Gain")

    def generate_diet_plan(self):
        height = self.height_input.value()
        weight = self.weight_input.value()
        age = self.age_input.value()
        target_weight = self.target_weight_input.value()
        plan_type = self.plan_type_combo.currentText()
        duration_days = self.duration_input.value()
        
        plan = generate_diet_plan(height, weight, age, target_weight, duration_days, plan_type)
        self.plan_preview.setText(plan)

    def save_diet_plan(self):
        member_id = self.member_combo.currentData()
        if member_id is None:
            QMessageBox.warning(self, "Selection Error", "Please select a member.")
            return
        
        plan_type = self.plan_type_combo.currentText()
        start_date = self.start_date_input.date().toString("yyyy-MM-dd")
        duration_days = self.duration_input.value()
        plan_details = self.plan_preview.toPlainText()
        
        if not plan_details:
            QMessageBox.warning(self, "Empty Plan", "Please generate a diet plan first.")
            return
        
        add_diet_plan(member_id, plan_type, start_date, duration_days, plan_details)
        QMessageBox.information(self, "Success", "Diet plan saved successfully!")
        
        # Refresh the view plans tab if the same member is selected
        if self.view_member_combo.currentData() == member_id:
            self.load_member_plans()

    def update_member_metrics(self):
        member_id = self.member_combo.currentData()
        if member_id is None:
            QMessageBox.warning(self, "Selection Error", "Please select a member.")
            return
        
        height = self.height_input.value()
        weight = self.weight_input.value()
        age = self.age_input.value()
        target_weight = self.target_weight_input.value()
        
        update_member_metrics(member_id, height, weight, age, target_weight)
        QMessageBox.information(self, "Success", "Member metrics updated successfully!")

    def load_member_plans(self):
        member_id = self.view_member_combo.currentData()
        if member_id is None:
            self.plans_list.clear()
            return
        
        plans = get_diet_plans_for_member(member_id)
        if not plans:
            self.plans_list.setText("No diet plans found for this member.")
            return
        
        plans_text = ""
        for i, plan in enumerate(plans):
            plan_id, member_id, plan_type, start_date, duration, details = plan
            plans_text += f"PLAN #{i+1} - {plan_type} ({start_date}, {duration} days)\n"
            plans_text += "=" * 50 + "\n"
            plans_text += details + "\n\n"
            plans_text += "=" * 50 + "\n\n"
        
        self.plans_list.setText(plans_text)

