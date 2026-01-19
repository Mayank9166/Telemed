"""Clear all data from database tables."""
import sqlite3
import os

# Path to database
DB_PATH = "telemed.db"

def clear_database():
    """Clear all tables in the database."""
    if not os.path.exists(DB_PATH):
        print(f"Database file {DB_PATH} not found!")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    print(f"Found {len(tables)} tables")
    
    # Disable foreign key checks
    cursor.execute("PRAGMA foreign_keys = OFF;")
    
    # Delete all data from each table
    for table in tables:
        table_name = table[0]
        if table_name != 'alembic_version':  # Keep migration history
            print(f"Clearing table: {table_name}")
            cursor.execute(f"DELETE FROM {table_name};")
    
    # Re-enable foreign key checks
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    conn.commit()
    conn.close()
    
    print("\n✅ All tables cleared successfully!")
    print("Migration history (alembic_version) was preserved.")

if __name__ == "__main__":
    clear_database()
