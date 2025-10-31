"""
Dashboard Widget
Shows overview and key metrics
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox, QGridLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from sqlalchemy.orm import Session
from datetime import date, timedelta
from decimal import Decimal

from src.managers import InventoryManager, ReportManager
from src.utils.formatters import format_currency_eur, format_currency_toman
import config


class DashboardWidget(QWidget):
    """Dashboard overview widget"""

    def __init__(self, db: Session, user, parent=None):
        super().__init__(parent)
        self.db = db
        self.user = user
        self.inventory_manager = InventoryManager(db)
        self.report_manager = ReportManager(db)

        self.init_ui()

    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Title
        title = QLabel("Dashboard")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # Metrics grid
        metrics_layout = QGridLayout()

        # This month P&L
        self.pl_group = self.create_metric_group("This Month P&L", "€0.00", "0 TMN")
        metrics_layout.addWidget(self.pl_group, 0, 0)

        # Inventory Value
        self.inventory_group = self.create_metric_group("Total Inventory Value", "€0.00", "")
        metrics_layout.addWidget(self.inventory_group, 0, 1)

        # Low Stock Alert
        self.low_stock_group = self.create_metric_group("Low Stock Items", "0", "items")
        metrics_layout.addWidget(self.low_stock_group, 0, 2)

        # Total Sales
        self.sales_group = self.create_metric_group("This Month Sales", "€0.00", "0 transactions")
        metrics_layout.addWidget(self.sales_group, 1, 0)

        # Total Expenses
        self.expenses_group = self.create_metric_group("This Month Expenses", "€0.00", "0 items")
        metrics_layout.addWidget(self.expenses_group, 1, 1)

        # Products
        self.products_group = self.create_metric_group("Active Products", "0", "products")
        metrics_layout.addWidget(self.products_group, 1, 2)

        layout.addLayout(metrics_layout)

        # Welcome message
        layout.addStretch()
        welcome = QLabel(f"Welcome, {self.user.full_name}!")
        welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome.setStyleSheet("color: #7f8c8d; font-size: 14px; margin-top: 20px;")
        layout.addWidget(welcome)

    def create_metric_group(self, title: str, value: str, subtitle: str) -> QGroupBox:
        """Create a metric display group"""
        group = QGroupBox(title)
        group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #3498db;
                border-radius: 5px;
                margin-top: 10px;
                padding: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)

        layout = QVBoxLayout()

        value_label = QLabel(value)
        value_font = QFont()
        value_font.setPointSize(16)
        value_font.setBold(True)
        value_label.setFont(value_font)
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet("color: #2c3e50;")

        subtitle_label = QLabel(subtitle)
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet("color: #7f8c8d;")

        layout.addWidget(value_label)
        layout.addWidget(subtitle_label)

        group.setLayout(layout)

        # Store labels for updating
        group.value_label = value_label
        group.subtitle_label = subtitle_label

        return group

    def refresh(self):
        """Refresh dashboard data"""
        try:
            # Get date range for this month
            today = date.today()
            start_of_month = date(today.year, today.month, 1)

            # Get P&L for this month
            pl_data = self.report_manager.calculate_profit_loss(start_of_month, today)

            net_profit_eur = float(pl_data['eur']['net_profit'])
            net_profit_toman = float(pl_data['toman']['net_profit'])

            self.pl_group.value_label.setText(format_currency_eur(net_profit_eur))
            self.pl_group.subtitle_label.setText(format_currency_toman(net_profit_toman))

            # Apply color based on profit/loss
            if net_profit_eur >= 0:
                self.pl_group.value_label.setStyleSheet("color: #27ae60;")
            else:
                self.pl_group.value_label.setStyleSheet("color: #e74c3c;")

            # Update sales
            revenue_eur = float(pl_data['eur']['revenue'])
            sales_count = pl_data['metrics']['number_of_sales']

            self.sales_group.value_label.setText(format_currency_eur(revenue_eur))
            self.sales_group.subtitle_label.setText(f"{sales_count} transactions")

            # Update expenses
            expenses_eur = float(pl_data['eur']['total_expenses'])
            expenses_count = pl_data['metrics']['number_of_expenses']

            self.expenses_group.value_label.setText(format_currency_eur(expenses_eur))
            self.expenses_group.subtitle_label.setText(f"{expenses_count} items")

            # Get inventory value
            inventory_report = self.report_manager.get_inventory_value_report()
            inventory_value = float(inventory_report['total_value_eur'])

            self.inventory_group.value_label.setText(format_currency_eur(inventory_value))
            self.inventory_group.subtitle_label.setText(
                f"{inventory_report['batch_count']} batches"
            )

            # Get low stock items
            low_stock_items = self.inventory_manager.get_low_stock_products(
                threshold=config.LOW_STOCK_THRESHOLD
            )

            self.low_stock_group.value_label.setText(str(len(low_stock_items)))
            self.low_stock_group.subtitle_label.setText("items")

            # Apply color if there are low stock items
            if len(low_stock_items) > 0:
                self.low_stock_group.value_label.setStyleSheet("color: #e74c3c;")
            else:
                self.low_stock_group.value_label.setStyleSheet("color: #27ae60;")

            # Get product count
            from src.models import Product
            product_count = self.db.query(Product).filter(Product.is_active == True).count()

            self.products_group.value_label.setText(str(product_count))
            self.products_group.subtitle_label.setText("products")

        except Exception as e:
            print(f"Error refreshing dashboard: {e}")
