
import sys
from pathlib import Path

import pyodbc

# Add the main project folder to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.database import get_connection


def main():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        print("\n===== AI BUSINESS INTELLIGENCE ANALYTICS =====")

        # 1. Calculate total revenue
        cursor.execute("""
            SELECT SUM(Revenue)
            FROM dbo.vw_CleanSalesData
        """)
        total_revenue = cursor.fetchone()[0]
        print(f"\nTotal Revenue: {total_revenue:,.2f}")

        # 2. Calculate total quantity sold
        cursor.execute("""
            SELECT SUM(Quantity)
            FROM dbo.vw_CleanSalesData
        """)
        total_quantity = cursor.fetchone()[0]
        print(f"Total Quantity Sold: {total_quantity}")

        # 3. Revenue by product
        cursor.execute("""
            SELECT Product, SUM(Revenue) AS Total_Revenue
            FROM dbo.vw_CleanSalesData
            GROUP BY Product
            ORDER BY Total_Revenue DESC
        """)

        print("\nRevenue by Product:")
        for row in cursor.fetchall():
            print(f"{row[0]}: {row[1]:,.2f}")

        # 4. Revenue by region
        cursor.execute("""
            SELECT Region, SUM(Revenue) AS Total_Revenue
            FROM dbo.vw_CleanSalesData
            GROUP BY Region
            ORDER BY Total_Revenue DESC
        """)

        print("\nRevenue by Region:")
        for row in cursor.fetchall():
            print(f"{row[0]}: {row[1]:,.2f}")

        # 5. Find the top-performing product
        cursor.execute("""
            SELECT TOP 1 Product, SUM(Revenue) AS Total_Revenue
            FROM dbo.vw_CleanSalesData
            GROUP BY Product
            ORDER BY Total_Revenue DESC
        """)
        top_product = cursor.fetchone()
        print(
            f"\nTop Product: {top_product[0]} "
            f"({top_product[1]:,.2f})"
        )

        # 6. Find the top-performing region
        cursor.execute("""
            SELECT TOP 1 Region, SUM(Revenue) AS Total_Revenue
            FROM dbo.vw_CleanSalesData
            GROUP BY Region
            ORDER BY Total_Revenue DESC
        """)
        top_region = cursor.fetchone()
        print(
            f"Top Region: {top_region[0]} "
            f"({top_region[1]:,.2f})"
        )

    finally:
        cursor.close()
        connection.close()
        print("\nDatabase connection closed.")


if __name__ == "__main__":
    main()
