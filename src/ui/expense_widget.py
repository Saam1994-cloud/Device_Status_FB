"""
Expense Management Widget
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QDialog,
    QFormLayout, QLineEdit, QDateEdit, QDoubleSpinBox, QComboBox,
    QTextEdit, QHeaderView, QGroupBox
)
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QFont
from sqlalchemy.orm import Session

from src.managers import ExpenseManager, AuditManager
from src.models import Purchase
from src.utils.formatters import format_date, format_currency_eur
import config


class ExpenseWidget(QWidget):
    """Widget for expense management"""

    def __init__(self, db: Session, user, parent=None):
        super().__init__(parent)
        self.db = db
        self.user = user
        self.expense_manager = ExpenseManager(db)
        self.audit_manager = AuditManager(db)

        self.init_ui()

    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Title
        title = QLabel("Expense Management")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # Buttons
        btn_layout = QHBoxLayout()

        add_btn = QPushButton("Add Expense")
        add_btn.clicked.connect(self.add_expense_dialog)
        btn_layout.addWidget(add_btn)

        allocate_btn = QPushButton("Allocate to Purchase")
        allocate_btn.clicked.connect(self.allocate_expense_dialog)
        btn_layout.addWidget(allocate_btn)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # Expenses table
        self.expenses_table = QTableWidget()
        self.expenses_table.setColumnCount(7)
        self.expenses_table.setHorizontalHeaderLabels([
            "ID", "Date", "Category", "Description", "Amount EUR", "Allocated", "Actions"
        ])
        self.expenses_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.expenses_table)

        # Refresh button
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_expenses)
        layout.addWidget(refresh_btn)

    def add_expense_dialog(self):
        """Show add expense dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Expense")
        dialog.setMinimumWidth(500)

        layout = QFormLayout()

        date_input = QDateEdit()
        date_input.setCalendarPopup(True)
        date_input.setDate(QDate.currentDate())
        date_input.setMaximumDate(QDate.currentDate())
        layout.addRow("Date:", date_input)

        category_input = QComboBox()
        category_input.addItems(config.EXPENSE_CATEGORIES)
        layout.addRow("Category:", category_input)

        description_input = QLineEdit()
        layout.addRow("Description:", description_input)

        amount_input = QDoubleSpinBox()
        amount_input.setRange(0.01, 999999)
        amount_input.setDecimals(2)
        amount_input.setPrefix("€ ")
        layout.addRow("Amount (EUR):", amount_input)

        notes_input = QTextEdit()
        notes_input.setMaximumHeight(80)
        layout.addRow("Notes:", notes_input)

        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow("", button_layout)

        dialog.setLayout(layout)

        def save_expense():
            try:
                expense = self.expense_manager.create_expense(
                    expense_date=date_input.date().toPyDate(),
                    category=category_input.currentText(),
                    description=description_input.text(),
                    amount_eur=amount_input.value(),
                    notes=notes_input.toPlainText() or None,
                    user_id=self.user.id
                )

                QMessageBox.information(dialog, "Success", "Expense created successfully!")
                dialog.accept()
                self.load_expenses()

            except Exception as e:
                QMessageBox.critical(dialog, "Error", str(e))

        save_btn.clicked.connect(save_expense)
        cancel_btn.clicked.connect(dialog.reject)

        dialog.exec()

    def allocate_expense_dialog(self):
        """Show expense allocation dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Allocate Expense to Purchase")
        dialog.setMinimumWidth(500)

        layout = QFormLayout()

        # Get unallocated expenses
        unallocated = self.expense_manager.get_unallocated_expenses()

        expense_combo = QComboBox()
        for expense in unallocated:
            expense_combo.addItem(
                f"{format_date(expense.expense_date)} - {expense.category} - €{float(expense.total_eur):.2f}",
                expense.id
            )
        layout.addRow("Expense:", expense_combo)

        # Get recent purchases
        purchases = self.db.query(Purchase).order_by(Purchase.purchase_date.desc()).limit(20).all()

        purchase_combo = QComboBox()
        for purchase in purchases:
            purchase_combo.addItem(
                f"{format_date(purchase.purchase_date)} - {purchase.supplier_name} - €{float(purchase.total_eur):.2f}",
                purchase.id
            )
        layout.addRow("Purchase:", purchase_combo)

        # Buttons
        button_layout = QHBoxLayout()
        allocate_btn = QPushButton("Allocate")
        cancel_btn = QPushButton("Cancel")
        button_layout.addWidget(allocate_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow("", button_layout)

        dialog.setLayout(layout)

        def do_allocate():
            try:
                if expense_combo.currentData() is None:
                    QMessageBox.warning(dialog, "Error", "No unallocated expenses available")
                    return

                allocations = self.expense_manager.allocate_expense_to_purchase(
                    expense_id=expense_combo.currentData(),
                    purchase_id=purchase_combo.currentData()
                )

                QMessageBox.information(
                    dialog,
                    "Success",
                    f"Expense allocated to {len(allocations)} inventory batches!"
                )
                dialog.accept()
                self.load_expenses()

            except Exception as e:
                QMessageBox.critical(dialog, "Error", str(e))

        allocate_btn.clicked.connect(do_allocate)
        cancel_btn.clicked.connect(dialog.reject)

        dialog.exec()

    def load_expenses(self):
        """Load expenses table"""
        try:
            expenses = self.expense_manager.get_all_expenses()

            self.expenses_table.setRowCount(0)

            for expense in expenses:
                row = self.expenses_table.rowCount()
                self.expenses_table.insertRow(row)

                self.expenses_table.setItem(row, 0, QTableWidgetItem(str(expense.id)))
                self.expenses_table.setItem(row, 1, QTableWidgetItem(format_date(expense.expense_date)))
                self.expenses_table.setItem(row, 2, QTableWidgetItem(expense.category))
                self.expenses_table.setItem(row, 3, QTableWidgetItem(expense.description[:50]))
                self.expenses_table.setItem(row, 4, QTableWidgetItem(format_currency_eur(expense.total_eur)))
                self.expenses_table.setItem(row, 5, QTableWidgetItem("Yes" if expense.is_allocated else "No"))

                # Delete button (only if not allocated)
                if not expense.is_allocated:
                    delete_btn = QPushButton("Delete")
                    delete_btn.clicked.connect(lambda checked, e_id=expense.id: self.delete_expense(e_id))
                    delete_btn.setStyleSheet("background-color: #e74c3c; color: white;")
                    self.expenses_table.setCellWidget(row, 6, delete_btn)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load expenses: {e}")

    def delete_expense(self, expense_id: int):
        """Delete an expense"""
        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            "Are you sure you want to delete this expense?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.expense_manager.delete_expense(expense_id)
                QMessageBox.information(self, "Success", "Expense deleted successfully.")
                self.load_expenses()

            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def refresh(self):
        """Refresh the widget"""
        self.load_expenses()
