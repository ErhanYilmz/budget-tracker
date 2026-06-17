"""
Personal Budget Tracker - Main Entry Point

COMP 204 Programming Studio - Project 3
Run with: python main.py
"""
import customtkinter as ctk

from database.db_manager import DatabaseManager
from views.main_window import MainWindow


def main():
    # Initialize database (creates tables and seeds defaults on first run)
    db = DatabaseManager()
    db.initialize()

    # Default appearance
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")

    # Launch app
    app = MainWindow(db)
    app.mainloop()


if __name__ == "__main__":
    main()
