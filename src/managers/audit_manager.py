"""
Audit Manager
Handles audit logging for all operations
"""
from datetime import datetime, date
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
import json

from src.models import AuditLog, User


class AuditManager:
    """Manager for audit logging"""

    def __init__(self, db: Session):
        self.db = db

    def log(self, action: str, user_id: Optional[int] = None,
           table_name: Optional[str] = None, record_id: Optional[int] = None,
           old_values: Optional[Dict] = None, new_values: Optional[Dict] = None,
           description: Optional[str] = None, ip_address: Optional[str] = None):
        """
        Create an audit log entry

        Args:
            action: Action performed (CREATE, UPDATE, DELETE, LOGIN, etc.)
            user_id: ID of user performing action
            table_name: Name of table affected
            record_id: ID of record affected
            old_values: Old values (for UPDATE/DELETE)
            new_values: New values (for CREATE/UPDATE)
            description: Human-readable description
            ip_address: IP address of user
        """
        # Convert dates to strings for JSON serialization
        if old_values:
            old_values = self._serialize_dict(old_values)

        if new_values:
            new_values = self._serialize_dict(new_values)

        audit_log = AuditLog(
            action=action,
            user_id=user_id,
            table_name=table_name,
            record_id=record_id,
            old_values=old_values,
            new_values=new_values,
            description=description,
            ip_address=ip_address
        )

        self.db.add(audit_log)
        self.db.commit()

    def _serialize_dict(self, data: Dict) -> Dict:
        """Convert dates and Decimals to JSON-serializable formats"""
        result = {}
        for key, value in data.items():
            if isinstance(value, (date, datetime)):
                result[key] = value.isoformat()
            elif hasattr(value, '__float__'):  # Decimal
                result[key] = float(value)
            else:
                result[key] = value
        return result

    def log_create(self, table_name: str, record_id: int, values: Dict,
                  user_id: Optional[int] = None, description: str = None):
        """Log a CREATE operation"""
        self.log(
            action="CREATE",
            user_id=user_id,
            table_name=table_name,
            record_id=record_id,
            new_values=values,
            description=description or f"Created {table_name} record"
        )

    def log_update(self, table_name: str, record_id: int,
                  old_values: Dict, new_values: Dict,
                  user_id: Optional[int] = None, description: str = None):
        """Log an UPDATE operation"""
        self.log(
            action="UPDATE",
            user_id=user_id,
            table_name=table_name,
            record_id=record_id,
            old_values=old_values,
            new_values=new_values,
            description=description or f"Updated {table_name} record"
        )

    def log_delete(self, table_name: str, record_id: int, values: Dict,
                  user_id: Optional[int] = None, description: str = None):
        """Log a DELETE operation"""
        self.log(
            action="DELETE",
            user_id=user_id,
            table_name=table_name,
            record_id=record_id,
            old_values=values,
            description=description or f"Deleted {table_name} record"
        )

    def log_login(self, user_id: int, username: str, ip_address: str = None):
        """Log a successful login"""
        self.log(
            action="LOGIN",
            user_id=user_id,
            description=f"User '{username}' logged in",
            ip_address=ip_address
        )

    def log_logout(self, user_id: int, username: str):
        """Log a logout"""
        self.log(
            action="LOGOUT",
            user_id=user_id,
            description=f"User '{username}' logged out"
        )

    def log_failed_login(self, username: str, ip_address: str = None):
        """Log a failed login attempt"""
        self.log(
            action="LOGIN_FAILED",
            description=f"Failed login attempt for username '{username}'",
            ip_address=ip_address
        )

    def get_logs(self, user_id: Optional[int] = None,
                action: Optional[str] = None,
                table_name: Optional[str] = None,
                start_date: Optional[datetime] = None,
                end_date: Optional[datetime] = None,
                limit: int = 100) -> List[AuditLog]:
        """
        Get audit logs with filters

        Args:
            user_id: Filter by user
            action: Filter by action type
            table_name: Filter by table
            start_date: Filter by start datetime
            end_date: Filter by end datetime
            limit: Maximum number of records

        Returns:
            List of AuditLog objects
        """
        query = self.db.query(AuditLog)

        if user_id:
            query = query.filter(AuditLog.user_id == user_id)

        if action:
            query = query.filter(AuditLog.action == action)

        if table_name:
            query = query.filter(AuditLog.table_name == table_name)

        if start_date:
            query = query.filter(AuditLog.timestamp >= start_date)

        if end_date:
            query = query.filter(AuditLog.timestamp <= end_date)

        return query.order_by(AuditLog.timestamp.desc()).limit(limit).all()

    def get_user_activity(self, user_id: int, days: int = 30) -> List[AuditLog]:
        """
        Get recent activity for a user

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            List of AuditLog objects
        """
        from datetime import timedelta

        start_date = datetime.now() - timedelta(days=days)

        return self.get_logs(user_id=user_id, start_date=start_date)

    def get_record_history(self, table_name: str, record_id: int) -> List[AuditLog]:
        """
        Get all audit logs for a specific record

        Args:
            table_name: Table name
            record_id: Record ID

        Returns:
            List of AuditLog objects
        """
        return self.db.query(AuditLog).filter(
            AuditLog.table_name == table_name,
            AuditLog.record_id == record_id
        ).order_by(AuditLog.timestamp.asc()).all()

    def get_recent_logs(self, limit: int = 50) -> List[AuditLog]:
        """Get most recent audit logs"""
        return self.db.query(AuditLog).order_by(
            AuditLog.timestamp.desc()
        ).limit(limit).all()
