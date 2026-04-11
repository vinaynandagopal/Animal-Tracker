import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "") 
DB_NAME = "animal_tracker_db"

def update_db():
    try:
        conn = mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME)
        cursor = conn.cursor()
        
        # Add columns if they don't exist
        print("Checking/adding columns...")
        
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN phone_number VARCHAR(20) DEFAULT NULL")
            print("Added phone_number column")
        except mysql.connector.Error as err:
            if err.errno == 1060: # Duplicate column name
                print("phone_number column already exists")
            else:
                raise
                
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN email VARCHAR(100) DEFAULT NULL")
            print("Added email column")
        except mysql.connector.Error as err:
            if err.errno == 1060:
                print("email column already exists")
            else:
                raise
                
        # Update admin user
        print("Migrating admin to aaryan...")
        cursor.execute("""
            UPDATE users 
            SET username='aaryan', phone_number='+91 9786333955', email='aaryandevaiah.ad@gmail.com'
            WHERE role='System Administrator'
        """)
        
        conn.commit()
        cursor.close()
        conn.close()
        print("Database schema and data updated successfully!")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    update_db()
