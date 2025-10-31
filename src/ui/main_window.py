"""
Main Application Window
"""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QStackedWidget, QPushButton, QToolBar, QStatusBar, QMessageBox,
    QMenuBar, QMenu
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction, QIcon, QFont
from sqlalchemy.orm import Session

from src.managers import AuthManager, AuditManager
from .currency_widget import CurrencyWidget
from .inventory_widget import InventoryWidget
from .expense_widget import ExpenseWidget
from .report_widget import ReportWidget
from .dashboard_widget import DashboardWidget
import config


class MainWindow(QMainWindow):
    """Main application window"""

    def __init__(self, db: Session, auth_manager: AuthManager, user):
        super().__init__()
        self.db = db
        self.auth_manager = auth_manager
        self.user = user
        self.audit_manager = AuditManager(db)

        self.setWindowTitle(f"{config.APP_NAME} - v{config.APP_VERSION}")
        self.setMinimumSize(1200, 800)

        # Initialize UI
        self.init_ui()
        self.init_menu()
        self.init_toolbar()
        self.init_statusbar()

        # Log user login
        self.audit_manager.log_login(user.id, user.username)

        # Set default page
        self.show_dashboard()

    def init_ui(self):
        """Initialize main UI components"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # User info bar
        user_bar = self.create_user_bar()
        main_layout.addWidget(user_bar)

        # Stacked widget for different screens
        self.stacked_widget = QStackedWidget()

        # Create pages
        self.dashboard_widget = DashboardWidget(self.db, self.user)
        self.currency_widget = CurrencyWidget(self.db, self.user)
        self.inventory_widget = InventoryWidget(self.db, self.user)
        self.expense_widget = ExpenseWidget(self.db, self.user)
        self.report_widget = ReportWidget(self.db, self.user)

        # Add pages to stacked widget
        self.stacked_widget.addWidget(self.dashboard_widget)
        self.stacked_widget.addWidget(self.currency_widget)
        self.stacked_widget.addWidget(self.inventory_widget)
        self.stacked_widget.addWidget(self.expense_widget)
        self.stacked_widget.addWidget(self.report_widget)

        main_layout.addWidget(self.stacked_widget)

    def create_user_bar(self):
        """Create user information bar"""
        user_widget = QWidget()
        user_widget.setStyleSheet("background-color: #2c3e50; color: white; padding: 5px;")

        layout = QHBoxLayout()
        user_widget.setLayout(layout)

        # User info
        user_label = QLabel(f"Logged in as: {self.user.full_name} ({self.user.role})")
        user_label.setStyleSheet("color: white; font-weight: bold;")
        layout.addWidget(user_label)

        layout.addStretch()

        # Logout button
        logout_btn = QPushButton("Logout")
        logout_btn.clicked.connect(self.logout)
        logout_btn.setStyleSheet(
            "background-color: #e74c3c; color: white; border: none; "
            "padding: 5px 15px; border-radius: 3px;"
        )
        layout.addWidget(logout_btn)

        return user_widget

    def init_menu(self):
        """Initialize menu bar"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        backup_action = QAction("&Backup Database", self)
        backup_action.triggered.connect(self.backup_database)
        file_menu.addAction(backup_action)

        file_menu.addSeparator()

        exit_action = QAction("E&xit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # View menu
        view_menu = menubar.addMenu("&View")

        dashboard_action = QAction("&Dashboard", self)
        dashboard_action.triggered.connect(self.show_dashboard)
        view_menu.addAction(dashboard_action)

        currency_action = QAction("&Currency Rates", self)
        currency_action.triggered.connect(self.show_currency)
        view_menu.addAction(currency_action)

        inventory_action = QAction("&Inventory", self)
        inventory_action.triggered.connect(self.show_inventory)
        view_menu.addAction(inventory_action)

        expense_action = QAction("&Expenses", self)
        expense_action.triggered.connect(self.show_expenses)
        view_menu.addAction(expense_action)

        report_action = QAction("&Reports", self)
        report_action.triggered.connect(self.show_reports)
        view_menu.addAction(report_action)

        # Admin menu (only for admins)
        if self.user.is_admin():
            admin_menu = menubar.addMenu("&Admin")

            users_action = QAction("Manage &Users", self)
            users_action.triggered.connect(self.manage_users)
            admin_menu.addAction(users_action)

            audit_action = QAction("&Audit Logs", self)
            audit_action.triggered.connect(self.show_audit_logs)
            admin_menu.addAction(audit_action)

        # Help menu
        help_menu = menubar.addMenu("&Help")

        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def init_toolbar(self):
        """Initialize toolbar"""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        # Dashboard
        dashboard_btn = QAction("Dashboard", self)
        dashboard_btn.triggered.connect(self.show_dashboard)
        toolbar.addAction(dashboard_btn)

        toolbar.addSeparator()

        # Currency
        currency_btn = QAction("Currency Rates", self)
        currency_btn.triggered.connect(self.show_currency)
        toolbar.addAction(currency_btn)

        # Inventory
        inventory_btn = QAction("Inventory", self)
        inventory_btn.triggered.connect(self.show_inventory)
        toolbar.addAction(inventory_btn)

        # Expenses
        expense_btn = QAction("Expenses", self)
        expense_btn.triggered.connect(self.show_expenses)
        toolbar.addAction(expense_btn)

        # Reports
        report_btn = QAction("Reports", self)
        report_btn.triggered.connect(self.show_reports)
        toolbar.addAction(report_btn)

    def init_statusbar(self):
        """Initialize status bar"""
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Ready")

    def show_dashboard(self):
        """Show dashboard page"""
        self.stacked_widget.setCurrentWidget(self.dashboard_widget)
        self.dashboard_widget.refresh()
        self.statusBar.showMessage("Dashboard")

    def show_currency(self):
        """Show currency management page"""
        self.stacked_widget.setCurrentWidget(self.currency_widget)
        self.currency_widget.refresh()
        self.statusBar.showMessage("Currency Rate Management")

    def show_inventory(self):
        """Show inventory management page"""
        self.stacked_widget.setCurrentWidget(self.inventory_widget)
        self.inventory_widget.refresh()
        self.statusBar.showMessage("Inventory Management")

    def show_expenses(self):
        """Show expense management page"""
        self.stacked_widget.setCurrentWidget(self.expense_widget)
        self.expense_widget.refresh()
        self.statusBar.showMessage("Expense Management")

    def show_reports(self):
        """Show reports page"""
        self.stacked_widget.setCurrentWidget(self.report_widget)
        self.report_widget.refresh()
        self.statusBar.showMessage("Reports and Analytics")

    def backup_database(self):
        """Backup database"""
        try:
            import shutil
            from datetime import datetime

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = config.BACKUP_DIR / f"backup_{timestamp}.db"

            shutil.copy2(config.DATABASE_PATH, backup_file)

            QMessageBox.information(
                self,
                "Backup Successful",
                f"Database backed up to:\n{backup_file}"
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Backup Failed",
                f"Failed to backup database: {str(e)}"
            )

    def manage_users(self):
        """Open user management dialog"""
        from .user_management_dialog import UserManagementDialog

        dialog = UserManagementDialog(self.db, self)
        dialog.exec()

    def show_audit_logs(self):
        """Show audit logs dialog"""
        from .audit_log_dialog import AuditLogDialog

        dialog = AuditLogDialog(self.db, self)
        dialog.exec()

    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self,
            f"About {config.APP_NAME}",
            f"<h2>{config.APP_NAME}</h2>"
            f"<p>Version {config.APP_VERSION}</p>"
            f"<p>A comprehensive import-export business management system.</p>"
            f"<p>Features:</p>"
            f"<ul>"
            f"<li>Currency rate management</li>"
            f"<li>FIFO inventory tracking</li>"
            f"<li>Expense allocation</li>"
            f"<li>Profit & Loss reporting</li>"
            f"<li>Audit logging</li>"
            f"</ul>"
            f"<p>&copy; 2024 All rights reserved</p>"
        )

    def logout(self):
        """Logout user"""
        reply = QMessageBox.question(
            self,
            "Confirm Logout",
            "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.audit_manager.log_logout(self.user.id, self.user.username)
            self.auth_manager.logout()
            self.close()

    def closeEvent(self, event):
        """Handle window close event"""
        reply = QMessageBox.question(
            self,
            "Confirm Exit",
            "Are you sure you want to exit?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            event.accept()
        else:
            event.ignore()
