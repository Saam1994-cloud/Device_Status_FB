"""
Inventory Management Widget
Handles purchases, sales, and inventory tracking
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTabWidget, QTableWidget, QTableWidgetItem, QMessageBox,
    QDialog, QFormLayout, QLineEdit, QDateEdit, QDoubleSpinBox,
    QComboBox, QTextEdit, QGroupBox, QHeaderView
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from sqlalchemy.orm import Session
from datetime import date

from src.managers import InventoryManager, CurrencyManager, AuditManager
from src.models import Product
from src.utils.formatters import format_date, format_currency_eur


class InventoryWidget(QWidget):
    """Widget for inventory management"""

    def __init__(self, db: Session, user, parent=None):
        super().__init__(parent)
        self.db = db
        self.user = user
        self.inventory_manager = InventoryManager(db)
        self.currency_manager = CurrencyManager(db)
        self.audit_manager = AuditManager(db)

        self.init_ui()

    def init_ui(self):
        """Initialize UI"""
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Title
        title = QLabel("Inventory Management")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)

        # Tab widget
        tabs = QTabWidget()

        # Products tab
        self.products_widget = self.create_products_tab()
        tabs.addTab(self.products_widget, "Products")

        # Purchases tab
        self.purchases_widget = self.create_purchases_tab()
        tabs.addTab(self.purchases_widget, "Purchases")

        # Sales tab
        self.sales_widget = self.create_sales_tab()
        tabs.addTab(self.sales_widget, "Sales")

        # Inventory tab
        self.inventory_tab = self.create_inventory_tab()
        tabs.addTab(self.inventory_tab, "Current Inventory")

        layout.addWidget(tabs)

    def create_products_tab(self):
        """Create products management tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        # Add product button
        add_btn = QPushButton("Add New Product")
        add_btn.clicked.connect(self.add_product_dialog)
        layout.addWidget(add_btn)

        # Products table
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(6)
        self.products_table.setHorizontalHeaderLabels([
            "ID", "SKU", "Name", "Category", "Unit", "Stock Qty"
        ])
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.products_table)

        return widget

    def create_purchases_tab(self):
        """Create purchases tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        # Add purchase button
        add_btn = QPushButton("Create Purchase Order")
        add_btn.clicked.connect(self.create_purchase_dialog)
        layout.addWidget(add_btn)

        # Purchases table
        self.purchases_table = QTableWidget()
        self.purchases_table.setColumnCount(6)
        self.purchases_table.setHorizontalHeaderLabels([
            "ID", "Date", "Supplier", "Total EUR", "Total TMN", "Items"
        ])
        self.purchases_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.purchases_table)

        return widget

    def create_sales_tab(self):
        """Create sales tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        # Add sale button
        add_btn = QPushButton("Create Sale")
        add_btn.clicked.connect(self.create_sale_dialog)
        layout.addWidget(add_btn)

        # Sales table
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(7)
        self.sales_table.setHorizontalHeaderLabels([
            "ID", "Date", "Customer", "Total TMN", "Total EUR", "COGS EUR", "Profit EUR"
        ])
        self.sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.sales_table)

        return widget

    def create_inventory_tab(self):
        """Create current inventory tab"""
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        # Inventory table
        self.inventory_table = QTableWidget()
        self.inventory_table.setColumnCount(7)
        self.inventory_table.setHorizontalHeaderLabels([
            "Product", "SKU", "Quantity", "Value EUR", "Batches", "Oldest Batch", "Age (days)"
        ])
        self.inventory_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.inventory_table)

        # Refresh button
        refresh_btn = QPushButton("Refresh Inventory")
        refresh_btn.clicked.connect(self.load_inventory)
        layout.addWidget(refresh_btn)

        return widget

    def add_product_dialog(self):
        """Show add product dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add New Product")
        dialog.setMinimumWidth(400)

        layout = QFormLayout()

        sku_input = QLineEdit()
        layout.addRow("SKU:", sku_input)

        name_input = QLineEdit()
        layout.addRow("Name:", name_input)

        category_input = QLineEdit()
        layout.addRow("Category:", category_input)

        unit_input = QComboBox()
        unit_input.addItems(["pcs", "kg", "m", "box", "carton", "pallet"])
        layout.addRow("Unit:", unit_input)

        description_input = QTextEdit()
        description_input.setMaximumHeight(80)
        layout.addRow("Description:", description_input)

        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")

        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addRow("", button_layout)

        dialog.setLayout(layout)

        def save_product():
            try:
                product = self.inventory_manager.create_product(
                    name=name_input.text(),
                    sku=sku_input.text(),
                    unit=unit_input.currentText(),
                    description=description_input.toPlainText(),
                    category=category_input.text()
                )

                QMessageBox.information(dialog, "Success", "Product created successfully!")
                dialog.accept()
                self.load_products()

            except Exception as e:
                QMessageBox.critical(dialog, "Error", str(e))

        save_btn.clicked.connect(save_product)
        cancel_btn.clicked.connect(dialog.reject)

        dialog.exec()

    def create_purchase_dialog(self):
        """Show create purchase dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Create Purchase Order")
        dialog.setMinimumWidth(600)
        dialog.setMinimumHeight(400)

        layout = QVBoxLayout()

        # Basic info
        form = QFormLayout()

        date_input = QDateEdit()
        date_input.setCalendarPopup(True)
        date_input.setDate(QDate.currentDate())
        date_input.setMaximumDate(QDate.currentDate())
        form.addRow("Purchase Date:", date_input)

        supplier_input = QLineEdit()
        form.addRow("Supplier:", supplier_input)

        ref_input = QLineEdit()
        form.addRow("Reference No:", ref_input)

        layout.addLayout(form)

        # Items (simplified - single item for now)
        items_group = QGroupBox("Purchase Items")
        items_layout = QFormLayout()

        product_combo = QComboBox()
        products = self.db.query(Product).filter(Product.is_active == True).all()
        for product in products:
            product_combo.addItem(f"{product.name} ({product.sku})", product.id)
        items_layout.addRow("Product:", product_combo)

        qty_input = QDoubleSpinBox()
        qty_input.setRange(0.01, 999999)
        qty_input.setValue(1)
        items_layout.addRow("Quantity:", qty_input)

        price_input = QDoubleSpinBox()
        price_input.setRange(0.01, 999999)
        price_input.setDecimals(2)
        price_input.setValue(100)
        price_input.setPrefix("€ ")
        items_layout.addRow("Unit Price (EUR):", price_input)

        items_group.setLayout(items_layout)
        layout.addWidget(items_group)

        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Create Purchase")
        cancel_btn = QPushButton("Cancel")
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        dialog.setLayout(layout)

        def save_purchase():
            try:
                items = [{
                    'product_id': product_combo.currentData(),
                    'quantity': qty_input.value(),
                    'unit_price_eur': price_input.value()
                }]

                purchase = self.inventory_manager.create_purchase(
                    purchase_date=date_input.date().toPyDate(),
                    supplier_name=supplier_input.text(),
                    items=items,
                    reference_number=ref_input.text() or None,
                    user_id=self.user.id
                )

                QMessageBox.information(dialog, "Success", "Purchase created successfully!")
                dialog.accept()
                self.load_purchases()
                self.load_inventory()

            except Exception as e:
                QMessageBox.critical(dialog, "Error", str(e))

        save_btn.clicked.connect(save_purchase)
        cancel_btn.clicked.connect(dialog.reject)

        dialog.exec()

    def create_sale_dialog(self):
        """Show create sale dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Create Sale")
        dialog.setMinimumWidth(600)

        layout = QVBoxLayout()

        # Basic info
        form = QFormLayout()

        date_input = QDateEdit()
        date_input.setCalendarPopup(True)
        date_input.setDate(QDate.currentDate())
        date_input.setMaximumDate(QDate.currentDate())
        form.addRow("Sale Date:", date_input)

        customer_input = QLineEdit()
        form.addRow("Customer:", customer_input)

        ref_input = QLineEdit()
        form.addRow("Reference No:", ref_input)

        layout.addLayout(form)

        # Items
        items_group = QGroupBox("Sale Items")
        items_layout = QFormLayout()

        product_combo = QComboBox()
        products = self.db.query(Product).filter(Product.is_active == True).all()
        for product in products:
            available = product.total_quantity
            product_combo.addItem(f"{product.name} (Available: {available})", product.id)
        items_layout.addRow("Product:", product_combo)

        qty_input = QDoubleSpinBox()
        qty_input.setRange(0.01, 999999)
        qty_input.setValue(1)
        items_layout.addRow("Quantity:", qty_input)

        price_input = QDoubleSpinBox()
        price_input.setRange(0.01, 9999999999)
        price_input.setDecimals(0)
        price_input.setValue(1000000)
        price_input.setSuffix(" TMN")
        items_layout.addRow("Unit Price (Toman):", price_input)

        items_group.setLayout(items_layout)
        layout.addWidget(items_group)

        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Create Sale")
        cancel_btn = QPushButton("Cancel")
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        dialog.setLayout(layout)

        def save_sale():
            try:
                items = [{
                    'product_id': product_combo.currentData(),
                    'quantity': qty_input.value(),
                    'unit_price_toman': price_input.value()
                }]

                sale = self.inventory_manager.create_sale(
                    sale_date=date_input.date().toPyDate(),
                    customer_name=customer_input.text(),
                    items=items,
                    reference_number=ref_input.text() or None,
                    user_id=self.user.id
                )

                QMessageBox.information(dialog, "Success", "Sale created successfully!")
                dialog.accept()
                self.load_sales()
                self.load_inventory()

            except Exception as e:
                QMessageBox.critical(dialog, "Error", str(e))

        save_btn.clicked.connect(save_sale)
        cancel_btn.clicked.connect(dialog.reject)

        dialog.exec()

    def load_products(self):
        """Load products table"""
        try:
            products = self.db.query(Product).filter(Product.is_active == True).all()

            self.products_table.setRowCount(0)

            for product in products:
                row = self.products_table.rowCount()
                self.products_table.insertRow(row)

                self.products_table.setItem(row, 0, QTableWidgetItem(str(product.id)))
                self.products_table.setItem(row, 1, QTableWidgetItem(product.sku))
                self.products_table.setItem(row, 2, QTableWidgetItem(product.name))
                self.products_table.setItem(row, 3, QTableWidgetItem(product.category or ""))
                self.products_table.setItem(row, 4, QTableWidgetItem(product.unit))
                self.products_table.setItem(row, 5, QTableWidgetItem(f"{product.total_quantity:.2f}"))

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load products: {e}")

    def load_purchases(self):
        """Load purchases table"""
        try:
            from src.models import Purchase

            purchases = self.db.query(Purchase).order_by(Purchase.purchase_date.desc()).limit(50).all()

            self.purchases_table.setRowCount(0)

            for purchase in purchases:
                row = self.purchases_table.rowCount()
                self.purchases_table.insertRow(row)

                self.purchases_table.setItem(row, 0, QTableWidgetItem(str(purchase.id)))
                self.purchases_table.setItem(row, 1, QTableWidgetItem(format_date(purchase.purchase_date)))
                self.purchases_table.setItem(row, 2, QTableWidgetItem(purchase.supplier_name))
                self.purchases_table.setItem(row, 3, QTableWidgetItem(format_currency_eur(purchase.total_eur)))
                self.purchases_table.setItem(row, 4, QTableWidgetItem(f"{float(purchase.total_toman):,.0f} TMN"))
                self.purchases_table.setItem(row, 5, QTableWidgetItem(str(len(purchase.items))))

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load purchases: {e}")

    def load_sales(self):
        """Load sales table"""
        try:
            from src.models import Sale

            sales = self.db.query(Sale).order_by(Sale.sale_date.desc()).limit(50).all()

            self.sales_table.setRowCount(0)

            for sale in sales:
                row = self.sales_table.rowCount()
                self.sales_table.insertRow(row)

                profit = float(sale.total_eur) - float(sale.total_cogs_eur)

                self.sales_table.setItem(row, 0, QTableWidgetItem(str(sale.id)))
                self.sales_table.setItem(row, 1, QTableWidgetItem(format_date(sale.sale_date)))
                self.sales_table.setItem(row, 2, QTableWidgetItem(sale.customer_name))
                self.sales_table.setItem(row, 3, QTableWidgetItem(f"{float(sale.total_toman):,.0f} TMN"))
                self.sales_table.setItem(row, 4, QTableWidgetItem(format_currency_eur(sale.total_eur)))
                self.sales_table.setItem(row, 5, QTableWidgetItem(format_currency_eur(sale.total_cogs_eur)))
                self.sales_table.setItem(row, 6, QTableWidgetItem(format_currency_eur(profit)))

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load sales: {e}")

    def load_inventory(self):
        """Load current inventory"""
        try:
            products = self.db.query(Product).filter(Product.is_active == True).all()

            self.inventory_table.setRowCount(0)

            for product in products:
                inventory_info = self.inventory_manager.get_product_inventory(product.id)

                if inventory_info['total_quantity'] > 0:
                    row = self.inventory_table.rowCount()
                    self.inventory_table.insertRow(row)

                    # Get oldest batch
                    oldest_batch = inventory_info['batches'][0] if inventory_info['batches'] else None
                    age_days = (date.today() - oldest_batch.purchase_date).days if oldest_batch else 0

                    self.inventory_table.setItem(row, 0, QTableWidgetItem(product.name))
                    self.inventory_table.setItem(row, 1, QTableWidgetItem(product.sku))
                    self.inventory_table.setItem(row, 2, QTableWidgetItem(f"{inventory_info['total_quantity']:.2f}"))
                    self.inventory_table.setItem(row, 3, QTableWidgetItem(format_currency_eur(inventory_info['total_value_eur'])))
                    self.inventory_table.setItem(row, 4, QTableWidgetItem(str(inventory_info['batch_count'])))
                    self.inventory_table.setItem(row, 5, QTableWidgetItem(format_date(oldest_batch.purchase_date) if oldest_batch else ""))
                    self.inventory_table.setItem(row, 6, QTableWidgetItem(str(age_days)))

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load inventory: {e}")

    def refresh(self):
        """Refresh all tabs"""
        self.load_products()
        self.load_purchases()
        self.load_sales()
        self.load_inventory()
