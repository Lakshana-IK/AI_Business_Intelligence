
import re
import ollama
import pandas as pd

from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from src.database import SERVER, DATABASE, DRIVER


# Create SQLAlchemy engine for SQL Server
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


def generate_sql_query(question):

    print("Generating SQL query...")

    if not question or not question.strip():
        raise ValueError("Please enter a SQL question.")

    q = question.lower()

    # Verified SQL template for highest-revenue-product questions
    if (
        "product" in q
        and "highest" in q
        and "revenue" in q
    ):

        query = """
        SELECT TOP 1
            Product,
            SUM(Revenue) AS Total_Revenue
        FROM dbo.vw_CleanSalesData
        GROUP BY Product
        ORDER BY Total_Revenue DESC
        """

        return query.strip()

    # AI-generated SQL for other supported questions
    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "system",
                "content": """
You are an expert Microsoft SQL Server assistant.

APPROVED DATABASE VIEW:
dbo.vw_CleanSalesData

AVAILABLE COLUMNS:
Order_ID
Order_Date
Product
Region
Quantity
Unit_Price
Revenue
Customer_ID

RULES:
1. Generate Microsoft SQL Server T-SQL only.
2. Use the exact approved view name.
3. Use only the listed columns.
4. Use TOP instead of LIMIT.
5. Generate only one SELECT statement.
6. Never use INSERT, UPDATE, DELETE, DROP,
   CREATE, ALTER, TRUNCATE or other modification commands.
7. Do not invent table or column names.
8. Return only SQL without Markdown.
"""
            },
            {
                "role": "user",
                "content": question
            }
        ],
        options={
            "num_ctx": 1024,
            "num_predict": 200,
            "temperature": 0.1
        }
    )

    query = response["message"]["content"].strip()
    query = query.replace("```sql", "").replace("```", "").strip()

    if not query:
        raise ValueError("The AI did not generate a SQL query.")

    return query


def validate_sql_query(query):

    if not query or not query.strip():
        raise ValueError("SQL query cannot be empty.")

    normalized = query.strip().lower()

    if not normalized.startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")

    # Reject SQL comments and multiple statements
    if any(marker in normalized for marker in [
        "--", "/*", "*/", "#"
    ]):
        raise ValueError("SQL comments are not allowed.")

    if ";" in normalized.rstrip(";"):
        raise ValueError("Multiple SQL statements are not allowed.")

    forbidden = re.compile(
        r"\b(insert|update|delete|drop|alter|create|truncate|"
        r"exec|execute|merge|grant|revoke|deny|backup|restore|"
        r"into|union)\b",
        re.IGNORECASE
    )

    if forbidden.search(normalized):
        raise ValueError("Unsafe SQL command detected.")

    approved_view = "dbo.vw_cleansalesdata"

    if approved_view not in normalized:
        raise ValueError(
            "Query must use dbo.vw_CleanSalesData."
        )

    # Only permit the approved view after FROM or JOIN
    table_references = re.findall(
        r"\b(?:from|join)\s+([a-zA-Z0-9_.]+)",
        normalized
    )

    if not table_references:
        raise ValueError("No approved data source found.")

    if any(
        table.strip("[]") != approved_view
        for table in table_references
    ):
        raise ValueError("Query references an unapproved table.")

    return True


def execute_sql_query(query):

    validate_sql_query(query)

    print("Executing SQL query...")

    with engine.connect() as connection:
        df = pd.read_sql_query(query, connection)

    return df


def run_sql_agent(question):

    print("SQL Agent started!")

    sql_query = generate_sql_query(question)

    print("\nGenerated SQL Query:")
    print(sql_query)

    results = execute_sql_query(sql_query)

    print("\nSQL query executed successfully!")

    return sql_query, results
