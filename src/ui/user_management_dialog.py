"""
User Management Dialog
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QMessageBox, QHeaderView, QFormLayout, QLineEdit,
    QComboBox, QLabel
)
from PyQt6.QtCore import Qt
from sqlalchemy.orm import Session

from src.managers import AuthManager
import config


class UserManagementDialog(QDialog):
    """Dialog for managing users (admin only)"""

    def __init__(self, db: Session, parent=None):
        super().__init__(parent)
        self.db = db
        self.auth_manager = AuthManager(db)

        self.setWindowTitle("User Management")
        self.setMinimumSize(600, 400)

        self.init_ui()
        self.load_users()

    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Add user button
        add_btn = QPushButton("Add New User")
        add_btn.clicked.connect(self.add_user_dialog)
        layout.addWidget(add_btn)

        # Users table
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(5)
        self.users_table.setHorizontalHeaderLabels([
            "ID", "Username", "Full Name", "Role", "Active"
        ])
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.users_table)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def add_user_dialog(self):
        """Show add user dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add New User")
        dialog.setMinimumWidth(400)

        layout = QFormLayout()

        username_input = QLineEdit()
        layout.addRow("Username:", username_input)

        password_input = QLineEdit()
        password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addRow("Password:", password_input)

        full_name_input = QLineEdit()
        layout.addRow("Full Name:", full_name_input)

        role_combo = QComboBox()
        role_combo.addItems([config.ROLE_ADMIN, config.ROLE_OPERATOR])
        layout.addRow("Role:", role_combo)

        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Create User")
        cancel_btn = QPushButton("Cancel")
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow("", button_layout)

        dialog.setLayout(layout)

        def save_user():
            try:
                user = self.auth_manager.create_user(
                    username=username_input.text(),
                    password=password_input.text(),
                    full_name=full_name_input.text(),
                    role=role_combo.currentText()
                )

                QMessageBox.information(dialog, "Success", "User created successfully!")
                dialog.accept()
                self.load_users()

            except Exception as e:
                QMessageBox.critical(dialog, "Error", str(e))

        save_btn.clicked.connect(save_user)
        cancel_btn.clicked.connect(dialog.reject)

        dialog.exec()

    def load_users(self):
        """Load users table"""
        users = self.auth_manager.get_all_users()

        self.users_table.setRowCount(0)

        for user in users:
            row = self.users_table.rowCount()
            self.users_table.insertRow(row)

            self.users_table.setItem(row, 0, QTableWidgetItem(str(user.id)))
            self.users_table.setItem(row, 1, QTableWidgetItem(user.username))
            self.users_table.setItem(row, 2, QTableWidgetItem(user.full_name))
            self.users_table.setItem(row, 3, QTableWidgetItem(user.role))
            self.users_table.setItem(row, 4, QTableWidgetItem("Yes" if user.is_active else "No"))
