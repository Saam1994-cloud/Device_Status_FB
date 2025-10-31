"""
Audit Log Dialog
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView
)
from sqlalchemy.orm import Session

from src.managers import AuditManager
from src.utils.formatters import format_datetime


class AuditLogDialog(QDialog):
    """Dialog for viewing audit logs"""

    def __init__(self, db: Session, parent=None):
        super().__init__(parent)
        self.db = db
        self.audit_manager = AuditManager(db)

        self.setWindowTitle("Audit Logs")
        self.setMinimumSize(800, 600)

        self.init_ui()
        self.load_logs()

    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Logs table
        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(6)
        self.logs_table.setHorizontalHeaderLabels([
            "Timestamp", "User", "Action", "Table", "Record ID", "Description"
        ])
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.logs_table)

        # Refresh button
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_logs)
        layout.addWidget(refresh_btn)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def load_logs(self):
        """Load audit logs"""
        logs = self.audit_manager.get_recent_logs(limit=100)

        self.logs_table.setRowCount(0)

        for log in logs:
            row = self.logs_table.rowCount()
            self.logs_table.insertRow(row)

            user_name = log.user.username if log.user else "System"

            self.logs_table.setItem(row, 0, QTableWidgetItem(format_datetime(log.timestamp)))
            self.logs_table.setItem(row, 1, QTableWidgetItem(user_name))
            self.logs_table.setItem(row, 2, QTableWidgetItem(log.action))
            self.logs_table.setItem(row, 3, QTableWidgetItem(log.table_name or ""))
            self.logs_table.setItem(row, 4, QTableWidgetItem(str(log.record_id) if log.record_id else ""))
            self.logs_table.setItem(row, 5, QTableWidgetItem(log.description or ""))
