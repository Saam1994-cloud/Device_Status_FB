"""
Reports and Analytics Widget
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QDateEdit, QGroupBox, QFormLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFileDialog, QTabWidget, QTextEdit
)
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QFont
from sqlalchemy.orm import Session
from datetime import date
import pandas as pd

from src.managers import ReportManager
from src.utils.formatters import format_date, format_currency_eur, format_currency_toman


class ReportWidget(QWidget):
    """Widget for reports and analytics"""

    def __init__(self, db: Session, user, parent=None):
        super().__init__(parent)
        self.db = db
        self.user = user
        self.report_manager = ReportManager(db)

        self.init_ui()

    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Title
        title = QLabel("Reports and Analytics")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # Date range selector
        range_group = QGroupBox("Report Period")
        range_layout = QFormLayout()

        self.start_date_input = QDateEdit()
        self.start_date_input.setCalendarPopup(True)
        self.start_date_input.setDate(QDate.currentDate().addMonths(-1))
        range_layout.addRow("Start Date:", self.start_date_input)

        self.end_date_input = QDateEdit()
        self.end_date_input.setCalendarPopup(True)
        self.end_date_input.setDate(QDate.currentDate())
        range_layout.addRow("End Date:", self.end_date_input)

        generate_btn = QPushButton("Generate Report")
        generate_btn.clicked.connect(self.generate_report)
        range_layout.addRow("", generate_btn)

        range_group.setLayout(range_layout)
        layout.addWidget(range_group)

        # Tabs for different reports
        self.tabs = QTabWidget()

        # P&L Summary tab
        self.pl_widget = QWidget()
        self.pl_layout = QVBoxLayout()
        self.pl_widget.setLayout(self.pl_layout)

        self.pl_text = QTextEdit()
        self.pl_text.setReadOnly(True)
        self.pl_layout.addWidget(self.pl_text)

        export_pl_btn = QPushButton("Export to Excel")
        export_pl_btn.clicked.connect(self.export_pl)
        self.pl_layout.addWidget(export_pl_btn)

        self.tabs.addTab(self.pl_widget, "P&L Summary")

        # Product sales tab
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(7)
        self.product_table.setHorizontalHeaderLabels([
            "Product", "SKU", "Qty Sold", "Revenue EUR", "COGS EUR", "Profit EUR", "Margin %"
        ])
        self.product_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabs.addTab(self.product_table, "Sales by Product")

        # Expense breakdown tab
        self.expense_table = QTableWidget()
        self.expense_table.setColumnCount(3)
        self.expense_table.setHorizontalHeaderLabels([
            "Category", "Amount EUR", "Percentage"
        ])
        self.expense_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabs.addTab(self.expense_table, "Expenses by Category")

        layout.addWidget(self.tabs)

    def generate_report(self):
        """Generate P&L report"""
        try:
            start_date = self.start_date_input.date().toPyDate()
            end_date = self.end_date_input.date().toPyDate()

            if start_date > end_date:
                QMessageBox.warning(self, "Invalid Range", "Start date must be before end date")
                return

            # Generate P&L
            pl_data = self.report_manager.calculate_profit_loss(start_date, end_date)

            # Display P&L summary
            summary_text = f"""
<h2>Profit & Loss Statement</h2>
<p><b>Period:</b> {format_date(start_date)} to {format_date(end_date)}</p>

<h3>Summary (EUR)</h3>
<table border="1" cellpadding="5" style="border-collapse: collapse; width: 100%;">
<tr><td><b>Revenue</b></td><td align="right">{format_currency_eur(pl_data['eur']['revenue'])}</td></tr>
<tr><td><b>Cost of Goods Sold</b></td><td align="right">{format_currency_eur(pl_data['eur']['cogs'])}</td></tr>
<tr style="border-top: 2px solid black;"><td><b>Gross Profit</b></td><td align="right">{format_currency_eur(pl_data['eur']['gross_profit'])}</td></tr>
<tr><td>&nbsp;</td><td>&nbsp;</td></tr>
<tr><td><b>Operating Expenses:</b></td><td>&nbsp;</td></tr>
<tr><td>&nbsp;&nbsp;&nbsp;Allocated Expenses</td><td align="right">{format_currency_eur(pl_data['eur']['allocated_expenses'])}</td></tr>
<tr><td>&nbsp;&nbsp;&nbsp;Unallocated Expenses</td><td align="right">{format_currency_eur(pl_data['eur']['unallocated_expenses'])}</td></tr>
<tr><td><b>Total Expenses</b></td><td align="right">{format_currency_eur(pl_data['eur']['total_expenses'])}</td></tr>
<tr><td>&nbsp;</td><td>&nbsp;</td></tr>
<tr style="border-top: 2px solid black; background-color: #e8f4f8;"><td><b>Net Profit</b></td><td align="right"><b>{format_currency_eur(pl_data['eur']['net_profit'])}</b></td></tr>
</table>

<h3>Summary (Toman)</h3>
<table border="1" cellpadding="5" style="border-collapse: collapse; width: 100%;">
<tr><td><b>Revenue</b></td><td align="right">{format_currency_toman(pl_data['toman']['revenue'])}</td></tr>
<tr><td><b>Cost of Goods Sold</b></td><td align="right">{format_currency_toman(pl_data['toman']['cogs'])}</td></tr>
<tr style="border-top: 2px solid black;"><td><b>Gross Profit</b></td><td align="right">{format_currency_toman(pl_data['toman']['gross_profit'])}</td></tr>
<tr><td><b>Total Expenses</b></td><td align="right">{format_currency_toman(pl_data['toman']['total_expenses'])}</td></tr>
<tr style="border-top: 2px solid black; background-color: #e8f4f8;"><td><b>Net Profit</b></td><td align="right"><b>{format_currency_toman(pl_data['toman']['net_profit'])}</b></td></tr>
</table>

<h3>Key Metrics</h3>
<ul>
<li><b>Gross Margin:</b> {float(pl_data['metrics']['gross_margin_pct']):.2f}%</li>
<li><b>Net Margin:</b> {float(pl_data['metrics']['net_margin_pct']):.2f}%</li>
<li><b>Number of Sales:</b> {pl_data['metrics']['number_of_sales']}</li>
<li><b>Number of Expenses:</b> {pl_data['metrics']['number_of_expenses']}</li>
</ul>
"""

            self.pl_text.setHtml(summary_text)
            self.current_pl_data = pl_data  # Store for export

            # Load product sales
            self.load_product_sales(start_date, end_date)

            # Load expense breakdown
            self.load_expense_breakdown(start_date, end_date)

            QMessageBox.information(self, "Success", "Report generated successfully!")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate report: {e}")

    def load_product_sales(self, start_date: date, end_date: date):
        """Load sales by product"""
        try:
            products = self.report_manager.get_sales_by_product(start_date, end_date)

            self.product_table.setRowCount(0)

            for product in products:
                row = self.product_table.rowCount()
                self.product_table.insertRow(row)

                self.product_table.setItem(row, 0, QTableWidgetItem(product['product_name']))
                self.product_table.setItem(row, 1, QTableWidgetItem(product['sku']))
                self.product_table.setItem(row, 2, QTableWidgetItem(f"{product['quantity_sold']:.2f}"))
                self.product_table.setItem(row, 3, QTableWidgetItem(format_currency_eur(product['revenue_eur'])))
                self.product_table.setItem(row, 4, QTableWidgetItem(format_currency_eur(product['cogs_eur'])))
                self.product_table.setItem(row, 5, QTableWidgetItem(format_currency_eur(product['profit_eur'])))
                self.product_table.setItem(row, 6, QTableWidgetItem(f"{float(product['margin_pct']):.2f}%"))

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load product sales: {e}")

    def load_expense_breakdown(self, start_date: date, end_date: date):
        """Load expense breakdown"""
        try:
            expenses = self.report_manager.get_expenses_by_category(start_date, end_date)

            self.expense_table.setRowCount(0)

            for expense in expenses:
                row = self.expense_table.rowCount()
                self.expense_table.insertRow(row)

                self.expense_table.setItem(row, 0, QTableWidgetItem(expense['category']))
                self.expense_table.setItem(row, 1, QTableWidgetItem(format_currency_eur(expense['amount_eur'])))
                self.expense_table.setItem(row, 2, QTableWidgetItem(f"{float(expense['percentage']):.2f}%"))

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load expenses: {e}")

    def export_pl(self):
        """Export P&L to Excel"""
        try:
            if not hasattr(self, 'current_pl_data'):
                QMessageBox.warning(self, "No Data", "Please generate a report first")
                return

            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Export P&L Report",
                f"PL_Report_{date.today()}.xlsx",
                "Excel Files (*.xlsx)"
            )

            if not file_path:
                return

            # Create DataFrame
            data = {
                'Metric': [
                    'Revenue (EUR)',
                    'COGS (EUR)',
                    'Gross Profit (EUR)',
                    'Expenses (EUR)',
                    'Net Profit (EUR)',
                    '',
                    'Revenue (TMN)',
                    'COGS (TMN)',
                    'Gross Profit (TMN)',
                    'Expenses (TMN)',
                    'Net Profit (TMN)',
                    '',
                    'Gross Margin %',
                    'Net Margin %'
                ],
                'Value': [
                    float(self.current_pl_data['eur']['revenue']),
                    float(self.current_pl_data['eur']['cogs']),
                    float(self.current_pl_data['eur']['gross_profit']),
                    float(self.current_pl_data['eur']['total_expenses']),
                    float(self.current_pl_data['eur']['net_profit']),
                    '',
                    float(self.current_pl_data['toman']['revenue']),
                    float(self.current_pl_data['toman']['cogs']),
                    float(self.current_pl_data['toman']['gross_profit']),
                    float(self.current_pl_data['toman']['total_expenses']),
                    float(self.current_pl_data['toman']['net_profit']),
                    '',
                    float(self.current_pl_data['metrics']['gross_margin_pct']),
                    float(self.current_pl_data['metrics']['net_margin_pct'])
                ]
            }

            df = pd.DataFrame(data)

            # Write to Excel
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='P&L Summary', index=False)

            QMessageBox.information(self, "Success", f"Report exported to:\n{file_path}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to export: {e}")

    def refresh(self):
        """Refresh the widget"""
        pass  # Reports are generated on demand
