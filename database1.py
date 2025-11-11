import mysql.connector

def connect_database():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="2003",   # change if needed
            database="student_management"
        )
        return conn
    except mysql.connector.Error as e:
        print(f"Database connection error: {e}")
        return None
