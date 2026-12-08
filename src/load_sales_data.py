
import pandas as pd
from database import get_connection

# 1. Load CSV data
df = pd.read_csv("data/raw/sales_data.csv")

# Convert Order_Date into Python date values
df["Order_Date"] = pd.to_datetime(df["Order_Date"]).dt.date

print("CSV loaded successfully!")
print("Total records:", len(df))

# 2. Replace missing values with None
df = df.astype(object).where(pd.notna(df), None)

# 3. Connect to SQL Server
connection = get_connection()
cursor = connection.cursor()

try:
    # 4. Remove the old view and table
    cursor.execute("""
        IF OBJECT_ID('dbo.vw_CleanSalesData', 'V') IS NOT NULL
            DROP VIEW dbo.vw_CleanSalesData;

        IF OBJECT_ID('dbo.SalesData', 'U') IS NOT NULL
            DROP TABLE dbo.SalesData;
    """)

    # 5. Create the updated table with Order_Date
    cursor.execute("""
        CREATE TABLE dbo.SalesData (
            Order_ID INT,
            Order_Date DATE,
            Product NVARCHAR(100),
            Region NVARCHAR(50),
            Quantity INT,
            Unit_Price DECIMAL(18,2),
            Revenue DECIMAL(18,2),
            Customer_ID INT NULL
        )
    """)

    # 6. Prepare records for insertion
    rows = [
        tuple(
            None if pd.isna(value)
            else value.item() if hasattr(value, "item")
            else value
            for value in row
        )
        for row in df.itertuples(index=False, name=None)
    ]

    # 7. Insert records into SQL Server
    insert_query = """
        INSERT INTO dbo.SalesData
        (Order_ID, Order_Date, Product, Region,
         Quantity, Unit_Price, Revenue, Customer_ID)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """

    cursor.fast_executemany = True
    cursor.executemany(insert_query, rows)

    # 8. Recreate the cleaned sales view
    cursor.execute("""
        CREATE VIEW dbo.vw_CleanSalesData
        AS
        SELECT DISTINCT
            Order_ID,
            Order_Date,
            Product,
            Region,
            Quantity,
            Unit_Price,
            Revenue,
            Customer_ID
        FROM dbo.SalesData;
    """)

    # 9. Save changes
    connection.commit()

    print("\nSales data inserted successfully!")

    # 10. Verify records
    cursor.execute("SELECT COUNT(*) FROM dbo.SalesData")
    raw_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM dbo.vw_CleanSalesData")
    clean_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT MIN(Order_Date), MAX(Order_Date)
        FROM dbo.vw_CleanSalesData
    """)
    date_range = cursor.fetchone()

    print("Records in SQL Server:", raw_count)
    print("Records after duplicate removal:", clean_count)
    print("Start Date:", date_range[0])
    print("End Date:", date_range[1])

except Exception as error:
    connection.rollback()
    print("Error loading sales data:", error)
    raise

finally:
    cursor.close()
    connection.close()

print("\nDatabase connection closed.")
