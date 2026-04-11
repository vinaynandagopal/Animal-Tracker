import mysql.connector
import os
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "") 
DB_NAME = "animal_tracker_db"

def init_db():
    print(f"Connecting to MySQL at {DB_HOST} with user {DB_USER}...")
    try:
        # Connect without database first to create it
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASS
        )
        cursor = conn.cursor()
        
        print(f"Creating database {DB_NAME}...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")
        
        print("Creating users table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(100) NOT NULL,
                phone_number VARCHAR(20) DEFAULT NULL,
                email VARCHAR(100) DEFAULT NULL
            )
        """)
        
        print("Creating detection_logs table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detection_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                animal_name VARCHAR(100) NOT NULL,
                confidence FLOAT NOT NULL,
                latitude FLOAT,
                longitude FLOAT,
                source VARCHAR(50),
                detected_at DATETIME NOT NULL
            )
        """)
        
        # Populate dummy users mapping to the matrices
        users = [
            ("aaryan", "password123", "System Administrator", "+91 9786333955", "aaryandevaiah.ad@gmail.com"),
            ("officer", "password123", "Forest Department Officer", None, None),
            ("farmer", "password123", "Farmer / Local Community", None, None),
            ("researcher", "password123", "Wildlife Researcher", None, None),
            ("guest", "password123", "Guest / Visitor", None, None)
        ]
        
        print("Inserting default users...")
        for username, password, role, phone, email in users:
            # Check if exists
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            if not cursor.fetchone():
                hashed_pw = generate_password_hash(password)
                cursor.execute(
                    "INSERT INTO users (username, password_hash, role, phone_number, email) VALUES (%s, %s, %s, %s, %s)",
                    (username, hashed_pw, role, phone, email)
                )
                print(f"Added {username} as {role}")
            else:
                print(f"User {username} already exists, skipping...")
        
        conn.commit()
        cursor.close()
        conn.close()
        print("Database initialization cleanly completed!")
        
    except mysql.connector.Error as err:
        print(f"Error: {err}")

if __name__ == "__main__":
    init_db()
