"""
Currency Rate Management Widget
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QDateEdit, QDoubleSpinBox, QGroupBox, QFormLayout, QFileDialog
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from sqlalchemy.orm import Session
from datetime import date
import pandas as pd
import csv

from src.managers import CurrencyManager, AuditManager
from src.utils.formatters import format_date


class CurrencyWidget(QWidget):
    """Widget for managing currency exchange rates"""

    def __init__(self, db: Session, user, parent=None):
        super().__init__(parent)
        self.db = db
        self.user = user
        self.currency_manager = CurrencyManager(db)
        self.audit_manager = AuditManager(db)

        self.init_ui()

    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Title
        title = QLabel("Currency Rate Management")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # Add rate form
        form_group = QGroupBox("Add/Update Exchange Rate")
        form_layout = QFormLayout()

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setMaximumDate(QDate.currentDate())
        form_layout.addRow("Date:", self.date_input)

        self.rate_input = QDoubleSpinBox()
        self.rate_input.setRange(0.01, 9999999.99)
        self.rate_input.setDecimals(4)
        self.rate_input.setSingleStep(100)
        self.rate_input.setValue(50000)
        self.rate_input.setSuffix(" TMN")
        form_layout.addRow("EUR to Toman Rate:", self.rate_input)

        button_layout = QHBoxLayout()

        add_btn = QPushButton("Add Rate")
        add_btn.clicked.connect(self.add_rate)
        button_layout.addWidget(add_btn)

        import_btn = QPushButton("Import from CSV")
        import_btn.clicked.connect(self.import_rates)
        button_layout.addWidget(import_btn)

        button_layout.addStretch()

        form_layout.addRow("", button_layout)
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        # Rates table
        table_label = QLabel("Exchange Rate History")
        table_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        layout.addWidget(table_label)

        self.rates_table = QTableWidget()
        self.rates_table.setColumnCount(4)
        self.rates_table.setHorizontalHeaderLabels(["ID", "Date", "EUR to TMN Rate", "Actions"])
        self.rates_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.rates_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.rates_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.rates_table)

        # Refresh button
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_rates)
        layout.addWidget(refresh_btn)

    def add_rate(self):
        """Add a new exchange rate"""
        try:
            rate_date = self.date_input.date().toPyDate()
            rate_value = self.rate_input.value()

            # Add rate
            self.currency_manager.add_rate(
                rate_date=rate_date,
                eur_to_toman=rate_value,
                user_id=self.user.id
            )

            # Log audit
            self.audit_manager.log_create(
                table_name="currency_rates",
                record_id=0,
                values={'date': rate_date, 'rate': rate_value},
                user_id=self.user.id,
                description=f"Added currency rate for {rate_date}"
            )

            QMessageBox.information(
                self,
                "Success",
                f"Exchange rate for {format_date(rate_date)} added successfully."
            )

            self.load_rates()

        except ValueError as e:
            QMessageBox.warning(
                self,
                "Validation Error",
                str(e)
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to add exchange rate: {str(e)}"
            )

    def import_rates(self):
        """Import rates from CSV file"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Import Exchange Rates",
                "",
                "CSV Files (*.csv);;All Files (*)"
            )

            if not file_path:
                return

            # Read CSV
            df = pd.read_csv(file_path)

            # Expected columns: date, rate
            if 'date' not in df.columns or 'rate' not in df.columns:
                QMessageBox.warning(
                    self,
                    "Invalid Format",
                    "CSV must contain 'date' and 'rate' columns."
                )
                return

            # Convert to list of dicts
            rates_data = df.to_dict('records')

            # Import
            result = self.currency_manager.import_rates_from_list(
                rates_data,
                user_id=self.user.id
            )

            QMessageBox.information(
                self,
                "Import Complete",
                f"Imported: {result['imported']}\nSkipped: {result['skipped']}"
            )

            self.load_rates()

        except Exception as e:
            QMessageBox.critical(
                self,
                "Import Error",
                f"Failed to import rates: {str(e)}"
            )

    def load_rates(self):
        """Load and display exchange rates"""
        try:
            rates = self.currency_manager.get_all_rates()

            self.rates_table.setRowCount(0)

            for rate in rates:
                row_position = self.rates_table.rowCount()
                self.rates_table.insertRow(row_position)

                self.rates_table.setItem(row_position, 0, QTableWidgetItem(str(rate.id)))
                self.rates_table.setItem(row_position, 1, QTableWidgetItem(format_date(rate.rate_date)))
                self.rates_table.setItem(row_position, 2, QTableWidgetItem(f"{float(rate.eur_to_toman):,.4f}"))

                # Delete button
                delete_btn = QPushButton("Delete")
                delete_btn.clicked.connect(lambda checked, r_id=rate.id: self.delete_rate(r_id))
                delete_btn.setStyleSheet("background-color: #e74c3c; color: white;")
                self.rates_table.setCellWidget(row_position, 3, delete_btn)

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"Failed to load rates: {str(e)}"
            )

    def delete_rate(self, rate_id: int):
        """Delete an exchange rate"""
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this exchange rate?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.currency_manager.delete_rate(rate_id)

                # Log audit
                self.audit_manager.log_delete(
                    table_name="currency_rates",
                    record_id=rate_id,
                    values={'id': rate_id},
                    user_id=self.user.id
                )

                QMessageBox.information(
                    self,
                    "Success",
                    "Exchange rate deleted successfully."
                )

                self.load_rates()

            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Error",
                    f"Failed to delete rate: {str(e)}"
                )

    def refresh(self):
        """Refresh the widget"""
        self.load_rates()
