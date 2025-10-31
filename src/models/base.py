"""
Database Base Configuration
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import StaticPool
import config

# Create engine with WAL mode for better concurrency
engine = create_engine(
    config.DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 30
    },
    poolclass=StaticPool,
    echo=False  # Set to True for SQL debugging
)

# Enable foreign key constraints for SQLite
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()

# Create base class for models
Base = declarative_base()

# Create session factory
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db():
    """
    Get database session with context manager support
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database - create all tables
    """
    from . import (
        User, CurrencyRate, Product, InventoryBatch,
        Purchase, PurchaseItem, Sale, SaleItem,
        Expense, ExpenseAllocation, AuditLog
    )
    Base.metadata.create_all(bind=engine)

    # Create indexes
    from sqlalchemy import Index

    # Add composite indexes for common queries
    if not any(idx.name == 'idx_currency_rate_date' for idx in CurrencyRate.__table__.indexes):
        Index('idx_currency_rate_date', CurrencyRate.rate_date.desc()).create(bind=engine)

    if not any(idx.name == 'idx_inventory_batch_date' for idx in InventoryBatch.__table__.indexes):
        Index('idx_inventory_batch_date', InventoryBatch.purchase_date).create(bind=engine)

    if not any(idx.name == 'idx_audit_timestamp' for idx in AuditLog.__table__.indexes):
        Index('idx_audit_timestamp', AuditLog.timestamp.desc()).create(bind=engine)
