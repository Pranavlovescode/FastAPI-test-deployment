import mysql.connector, os
from dotenv import load_dotenv
load_dotenv()



# Connect to MySQL
conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),        # MySQL server address
    user=os.getenv("DB_USER"),             # MySQL username
    password=os.getenv("DB_PASS"),# MySQL password
    database=os.getenv("DB")  # Database name
)

cursor = conn.cursor()

# Create table if not exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    salary DECIMAL(10,2) NOT NULL,
    designation VARCHAR(100) NOT NULL
)
""")

conn.commit()

print("Table created successfully!")
