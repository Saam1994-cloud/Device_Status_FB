"""
Authentication Manager
Handles user authentication and session management
"""
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session

from src.models import User
from src.utils.validators import validate_username
import config


class AuthManager:
    """Manager for authentication and user management"""

    def __init__(self, db: Session):
        self.db = db
        self.current_user: Optional[User] = None

    def create_user(self, username: str, password: str, full_name: str,
                   role: str = config.ROLE_OPERATOR) -> User:
        """
        Create a new user

        Args:
            username: Unique username
            password: Password (will be hashed)
            full_name: Full name of user
            role: User role (admin or operator)

        Returns:
            Created User object

        Raises:
            ValueError: If validation fails or username exists
        """
        # Validate inputs
        validate_username(username)

        if role not in [config.ROLE_ADMIN, config.ROLE_OPERATOR]:
            raise ValueError(f"Invalid role. Must be '{config.ROLE_ADMIN}' or '{config.ROLE_OPERATOR}'")

        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters long")

        # Check if username exists
        existing = self.db.query(User).filter(User.username == username).first()
        if existing:
            raise ValueError(f"Username '{username}' already exists")

        # Create user
        user = User(
            username=username,
            full_name=full_name,
            role=role,
            is_active=True
        )
        user.set_password(password)

        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user

    def login(self, username: str, password: str) -> User:
        """
        Authenticate user

        Args:
            username: Username
            password: Password

        Returns:
            User object if authentication successful

        Raises:
            ValueError: If authentication fails
        """
        user = self.db.query(User).filter(
            User.username == username,
            User.is_active == True
        ).first()

        if not user:
            raise ValueError("Invalid username or password")

        if not user.check_password(password):
            raise ValueError("Invalid username or password")

        # Update last login
        user.last_login = datetime.now()
        self.db.commit()

        # Set current user
        self.current_user = user

        return user

    def logout(self):
        """Logout current user"""
        self.current_user = None

    def get_current_user(self) -> Optional[User]:
        """Get currently logged in user"""
        return self.current_user

    def is_authenticated(self) -> bool:
        """Check if a user is logged in"""
        return self.current_user is not None

    def has_permission(self, permission: str) -> bool:
        """
        Check if current user has permission

        Args:
            permission: Permission to check (e.g., 'admin')

        Returns:
            True if user has permission
        """
        if not self.current_user:
            return False

        if permission == 'admin':
            return self.current_user.is_admin()

        return True  # Operators have basic permissions

    def change_password(self, user_id: int, old_password: str, new_password: str) -> bool:
        """
        Change user password

        Args:
            user_id: User ID
            old_password: Current password
            new_password: New password

        Returns:
            True if password changed successfully

        Raises:
            ValueError: If validation fails
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")

        if not user.check_password(old_password):
            raise ValueError("Current password is incorrect")

        if len(new_password) < 6:
            raise ValueError("New password must be at least 6 characters long")

        user.set_password(new_password)
        self.db.commit()

        return True

    def get_all_users(self) -> list:
        """Get all users"""
        return self.db.query(User).all()

    def deactivate_user(self, user_id: int) -> bool:
        """
        Deactivate a user

        Args:
            user_id: User ID

        Returns:
            True if deactivated

        Raises:
            ValueError: If user not found
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")

        user.is_active = False
        self.db.commit()

        return True

    def activate_user(self, user_id: int) -> bool:
        """
        Activate a user

        Args:
            user_id: User ID

        Returns:
            True if activated

        Raises:
            ValueError: If user not found
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")

        user.is_active = True
        self.db.commit()

        return True

    def create_default_admin(self) -> User:
        """
        Create default admin user if no users exist

        Returns:
            Admin user object
        """
        # Check if any users exist
        user_count = self.db.query(User).count()

        if user_count > 0:
            return None

        # Create default admin
        admin = self.create_user(
            username="admin",
            password="admin123",  # Should be changed immediately
            full_name="Administrator",
            role=config.ROLE_ADMIN
        )

        return admin
