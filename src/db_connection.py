import psycopg2
from psycopg2 import sql
import pandas as pd

# Connect to PostgreSQL (create DB if needed)
def create_database_if_not_exists():
    conn = psycopg2.connect(
        dbname='postgres',
        user='postgres',
        password='post1234',  # Replace with your PostgreSQL password
        host='localhost',
        port='5432'
    )
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname = 'salesdb'")
    exists = cur.fetchone()
    if not exists:
        cur.execute(sql.SQL("CREATE DATABASE salesdb"))
        print("✅ Database 'salesdb' created successfully!")
    else:
        print("ℹ️ Database 'salesdb' already exists.")
    cur.close()
    conn.close()

def connect_to_salesdb():
    conn = psycopg2.connect(
        dbname='salesdb',
        user='postgres',
        password='post1234',
        host='localhost',
        port='5432'
    )
    return conn

# Create table if not exists
def create_table():
    conn = connect_to_salesdb()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sales_data (
            id SERIAL PRIMARY KEY,
            month VARCHAR(20),
            region VARCHAR(50),
            product VARCHAR(50),
            total_sales INTEGER
        )
    """)
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Table 'sales_data' ready!")

# Load CSV data
def insert_csv_data(csv_path):
    print(f"ℹ️ Inserting data from {csv_path}...")
    conn = connect_to_salesdb()
    cur = conn.cursor()
    
    # Optional: clear table to avoid duplicates
    cur.execute("TRUNCATE TABLE sales_data;")
    
    df = pd.read_csv(csv_path)
    for _, row in df.iterrows():
        cur.execute("""
            INSERT INTO sales_data (month, region, product, total_sales)
            VALUES (%s, %s, %s, %s)
        """, (row['month'], row['region'], row['product'], int(row['total_sales'])))
    
    conn.commit()
    cur.close()
    conn.close()
    print(f"✅ CSV data inserted from {csv_path}")

# Fetch data as DataFrame
def fetch_and_display_data():
    conn = connect_to_salesdb()
    cur = conn.cursor()
    cur.execute("SELECT month, region, product, total_sales FROM sales_data ORDER BY id;")
    rows = cur.fetchall()
    df = pd.DataFrame(rows, columns=['month', 'region', 'product', 'total_sales'])
    cur.close()
    conn.close()
    return df




    
