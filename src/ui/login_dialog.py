"""
Login Dialog
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QGroupBox, QFormLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QFont
from sqlalchemy.orm import Session

from src.managers import AuthManager
import config


class LoginDialog(QDialog):
    """Login dialog for user authentication"""

    # Signal emitted when login successful
    login_successful = pyqtSignal(object)  # User object

    def __init__(self, db: Session, parent=None):
        super().__init__(parent)
        self.db = db
        self.auth_manager = AuthManager(db)
        self.user = None

        self.setWindowTitle(f"{config.APP_NAME} - Login")
        self.setModal(True)
        self.setFixedSize(400, 250)

        self.init_ui()

    def init_ui(self):
        """Initialize UI components"""
        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Title
        title_label = QLabel(config.APP_NAME)
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        version_label = QLabel(f"Version {config.APP_VERSION}")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version_label)

        # Login form group
        login_group = QGroupBox("Please Login")
        form_layout = QFormLayout()

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        self.username_input.returnPressed.connect(self.handle_login)
        form_layout.addRow("Username:", self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.returnPressed.connect(self.handle_login)
        form_layout.addRow("Password:", self.password_input)

        login_group.setLayout(form_layout)
        layout.addWidget(login_group)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.login_button = QPushButton("Login")
        self.login_button.setDefault(True)
        self.login_button.clicked.connect(self.handle_login)
        self.login_button.setMinimumWidth(100)
        button_layout.addWidget(self.login_button)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        self.cancel_button.setMinimumWidth(100)
        button_layout.addWidget(self.cancel_button)

        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Set focus to username
        self.username_input.setFocus()

    def handle_login(self):
        """Handle login attempt"""
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(
                self,
                "Validation Error",
                "Please enter both username and password."
            )
            return

        try:
            # Attempt login
            user = self.auth_manager.login(username, password)

            self.user = user
            self.login_successful.emit(user)
            self.accept()

        except ValueError as e:
            QMessageBox.critical(
                self,
                "Login Failed",
                str(e)
            )
            self.password_input.clear()
            self.password_input.setFocus()

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"An unexpected error occurred: {str(e)}"
            )

    def get_user(self):
        """Get authenticated user"""
        return self.user

    def get_auth_manager(self):
        """Get auth manager instance"""
        return self.auth_manager
