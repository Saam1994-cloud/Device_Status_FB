"""
Import-Export Manager Application
Main Entry Point
"""
import sys
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt

# Add src to path
sys.path.insert(0, str(__file__).rsplit('/', 1)[0])

import config
from src.models import init_db, SessionLocal
from src.managers import AuthManager
from src.ui import LoginDialog, MainWindow


class Application:
    """Main application class"""

    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName(config.APP_NAME)
        self.app.setApplicationVersion(config.APP_VERSION)

        # Set application style
        self.app.setStyle('Fusion')

        # Initialize database
        self.init_database()

        # Create database session
        self.db = SessionLocal()

        # Ensure default admin exists
        self.ensure_default_admin()

        # Show login
        self.show_login()

    def init_database(self):
        """Initialize database and create tables"""
        try:
            init_db()
            print("Database initialized successfully")
        except Exception as e:
            QMessageBox.critical(
                None,
                "Database Error",
                f"Failed to initialize database:\n{str(e)}"
            )
            sys.exit(1)

    def ensure_default_admin(self):
        """Ensure default admin user exists"""
        try:
            auth_manager = AuthManager(self.db)
            admin = auth_manager.create_default_admin()

            if admin:
                print("Default admin user created:")
                print("Username: admin")
                print("Password: admin123")
                print("IMPORTANT: Please change the password after first login!")

        except Exception as e:
            print(f"Note: {e}")

    def show_login(self):
        """Show login dialog"""
        login_dialog = LoginDialog(self.db)
        login_dialog.login_successful.connect(self.on_login_success)

        if login_dialog.exec():
            # Login successful
            pass
        else:
            # Login cancelled
            sys.exit(0)

    def on_login_success(self, user):
        """Handle successful login"""
        try:
            # Get auth manager from login dialog
            auth_manager = AuthManager(self.db)
            auth_manager.current_user = user

            # Create and show main window
            self.main_window = MainWindow(self.db, auth_manager, user)
            self.main_window.show()

        except Exception as e:
            QMessageBox.critical(
                None,
                "Error",
                f"Failed to start application:\n{str(e)}"
            )
            sys.exit(1)

    def run(self):
        """Run the application"""
        try:
            return self.app.exec()
        except Exception as e:
            QMessageBox.critical(
                None,
                "Fatal Error",
                f"Application crashed:\n{str(e)}"
            )
            return 1
        finally:
            # Clean up
            self.db.close()


def main():
    """Main function"""
    app = Application()
    sys.exit(app.run())


if __name__ == "__main__":
    main()
