
import pyodbc

# SQL Server connection details
SERVER = r"DESKTOP-MT2GIUK\SQLEXPRESS"
DATABASE = "AI_Business_Intelligence_DB"
DRIVER = "ODBC Driver 18 for SQL Server"


def get_connection():

    connection_string = (
        f"DRIVER={{{DRIVER}}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    try:
        connection = pyodbc.connect(connection_string)

        print("Successfully connected to SQL Server!")

        return connection

    except pyodbc.Error as error:
        print("Database connection failed!")
        print(error)
        raise


if __name__ == "__main__":
    connection = get_connection()

    cursor = connection.cursor()
    cursor.execute("SELECT DB_NAME()")

    print("Connected Database:", cursor.fetchone()[0])

    cursor.close()
    connection.close()

    print("Connection closed.")
