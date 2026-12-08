
import pandas as pd
import numpy as np

# Generate reproducible sample data
np.random.seed(42)

# Generate 365 days of sales transactions
dates = pd.date_range(
    start="2025-01-01",
    periods=365,
    freq="D"
)

products = ["Laptop", "Mobile", "Tablet", "Headphones"]
regions = ["South", "North", "East", "West"]

product_prices = {
    "Laptop": 50000,
    "Mobile": 20000,
    "Tablet": 15000,
    "Headphones": 3000
}

records = []

order_id = 1001

for date in dates:

    # Generate 5 to 15 orders per day
    daily_orders = np.random.randint(5, 16)

    for _ in range(daily_orders):

        product = np.random.choice(products)
        region = np.random.choice(regions)

        quantity = np.random.randint(1, 8)
        unit_price = product_prices[product]

        # Add gradual sales growth and weekly variation
        growth_factor = 1 + (date.day_of_year / 365) * 0.30
        weekly_factor = 1.15 if date.day_of_week in [5, 6] else 1.0

        revenue = (
            quantity
            * unit_price
            * growth_factor
            * weekly_factor
        )

        revenue = round(revenue, 2)

        customer_id = np.random.randint(1, 501)

        records.append({
            "Order_ID": order_id,
            "Order_Date": date,
            "Product": product,
            "Region": region,
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Revenue": revenue,
            "Customer_ID": customer_id
        })

        order_id += 1


# Convert records into DataFrame
df = pd.DataFrame(records)

# Save dataset
df.to_csv("data/raw/sales_data.csv", index=False)

print("Sales dataset generated successfully!")
print("\nDataset Preview:")
print(df.head())

print("\nDataset Information:")
print("Total Records:", len(df))
print("Total Columns:", len(df.columns))
print("Date Range:", df["Order_Date"].min(), "to", df["Order_Date"].max())
print("Total Revenue:", round(df["Revenue"].sum(), 2))
