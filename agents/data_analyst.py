
import pandas as pd
import ollama

from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from src.database import SERVER, DATABASE, DRIVER


# Create a SQLAlchemy engine for SQL Server
connection_string = (
    f"DRIVER={{{DRIVER}}};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

connection_url = URL.create(
    "mssql+pyodbc",
    query={"odbc_connect": connection_string}
)

engine = create_engine(
    connection_url,
    pool_pre_ping=True
)


def get_sales_summary():

    query = """
    SELECT
        Product,
        Region,
        SUM(Revenue) AS Total_Revenue,
        SUM(Quantity) AS Total_Quantity,
        COUNT(*) AS Total_Orders
    FROM dbo.vw_CleanSalesData
    GROUP BY Product, Region
    ORDER BY Total_Revenue DESC;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)


def get_product_revenue_summary():

    query = """
    SELECT
        Product,
        SUM(Revenue) AS Total_Revenue
    FROM dbo.vw_CleanSalesData
    GROUP BY Product
    ORDER BY Total_Revenue DESC;
    """

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)


def run_data_analyst(question):

    print("Data Analyst Agent started!")

    if not question or not question.strip():
        return "Please enter a business question."

    # Get accurate product-level revenue from SQL
    product_data = get_product_revenue_summary()

    if product_data.empty:
        return "No product sales data is available."

    # Handle highest-revenue product questions using Python
    if "product" in question.lower() and "highest" in question.lower():

        top_product = product_data.iloc[0]

        product = top_product["Product"]
        revenue = top_product["Total_Revenue"]

        answer = (
            f"The product with the highest total revenue is {product}. "
            f"Its total revenue is {revenue:,.2f}."
        )

        print("Data Analyst Agent completed!")

        return answer

    # Get detailed sales data for other questions
    sales_data = get_sales_summary()

    context = f"""
PRODUCT-LEVEL REVENUE:

{product_data.to_string(index=False)}

PRODUCT AND REGION SALES:

{sales_data.to_string(index=False)}
"""

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a business data analyst. "
                    "Answer using only the supplied sales data. "
                    "Do not invent numbers. "
                    "Do not use a regional figure as a product's "
                    "overall revenue. "
                    "Do not add a currency symbol because no currency "
                    "is specified. "
                    "Explain results in simple language."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Sales data:\n{context}\n\n"
                    f"Question: {question}"
                )
            }
        ],
        options={
            "num_ctx": 1024,
            "num_predict": 200
        }
    )

    print("Data Analyst Agent completed!")

    return response["message"]["content"]
