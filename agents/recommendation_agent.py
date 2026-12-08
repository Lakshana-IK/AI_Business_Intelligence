
from agents.data_analyst import get_sales_summary


def run_recommendation_agent():

    print("Recommendation Agent started!")

    # Step 1: Retrieve sales information from SQL Server
    sales_data = get_sales_summary()

    if sales_data.empty:
        return "No sales data is available for recommendations."

    # Step 2: Validate required columns
    required_columns = [
        "Product",
        "Region",
        "Total_Revenue"
    ]

    for column in required_columns:
        if column not in sales_data.columns:
            return f"Required column is missing: {column}"

    # Step 3: Clean revenue values
    sales_data["Total_Revenue"] = (
        sales_data["Total_Revenue"]
        .astype(float)
    )

    sales_data = sales_data.dropna(
        subset=["Product", "Region", "Total_Revenue"]
    )

    if sales_data.empty:
        return "No valid sales records are available."

    # Step 4: Calculate product-level performance
    product_summary = (
        sales_data.groupby("Product", as_index=False)
        ["Total_Revenue"].sum()
        .sort_values("Total_Revenue", ascending=False)
    )

    # Step 5: Calculate region-level performance
    region_summary = (
        sales_data.groupby("Region", as_index=False)
        ["Total_Revenue"].sum()
        .sort_values("Total_Revenue", ascending=False)
    )

    # Step 6: Identify top and bottom product-region combinations
    combination_summary = (
        sales_data.sort_values(
            "Total_Revenue",
            ascending=False
        )
    )

    top_combination = combination_summary.iloc[0]
    lowest_combination = combination_summary.iloc[-1]

    # Step 7: Identify highest and lowest performers
    top_product = product_summary.iloc[0]
    lowest_product = product_summary.iloc[-1]

    top_region = region_summary.iloc[0]
    lowest_region = region_summary.iloc[-1]

    # Step 8: Generate verified business observations
    observations = f"""
BUSINESS SALES PERFORMANCE OBSERVATIONS

Highest Revenue Product:
{top_product['Product']} - {top_product['Total_Revenue']:,.2f}

Lowest Revenue Product:
{lowest_product['Product']} - {lowest_product['Total_Revenue']:,.2f}

Highest Revenue Region:
{top_region['Region']} - {top_region['Total_Revenue']:,.2f}

Lowest Revenue Region:
{lowest_region['Region']} - {lowest_region['Total_Revenue']:,.2f}

Highest Revenue Product-Region Combination:
{top_combination['Product']} in {top_combination['Region']}
Revenue: {top_combination['Total_Revenue']:,.2f}

Lowest Revenue Product-Region Combination:
{lowest_combination['Product']} in {lowest_combination['Region']}
Revenue: {lowest_combination['Total_Revenue']:,.2f}
"""

    # Step 9: Generate three data-driven recommendations
    recommendations = f"""
1. Review the highest-performing product

   Data observation:
   {top_product['Product']} generated the highest product revenue
   of {top_product['Total_Revenue']:,.2f}.

   Suggested action:
   Review this product's sales trends, profit margins and
   availability to understand what is contributing to its
   strong revenue performance.


2. Investigate the lowest-performing product

   Data observation:
   {lowest_product['Product']} generated the lowest product revenue
   of {lowest_product['Total_Revenue']:,.2f}.

   Suggested action:
   Examine its pricing, sales trends, customer feedback and
   product-level costs before deciding whether to adjust
   pricing or try a promotional campaign.


3. Investigate regional sales differences

   Data observation:
   {top_region['Region']} generated the highest regional revenue
   of {top_region['Total_Revenue']:,.2f}, while
   {lowest_region['Region']} generated the lowest regional revenue
   of {lowest_region['Total_Revenue']:,.2f}.

   Suggested action:
   Compare customer segments, order volumes and product mix
   across these regions. Use the findings to identify whether
   a targeted regional sales strategy is worth testing.
"""

    # Step 10: Combine observations and recommendations
    final_answer = f"""
{observations}

THREE DATA-DRIVEN BUSINESS RECOMMENDATIONS

{recommendations}

IMPORTANT NOTE:
These recommendations are based on historical revenue data.
Additional information such as profit margins, inventory,
customer behaviour and marketing costs should be reviewed
before making business decisions.
"""

    print("Recommendation Agent completed!")

    return final_answer.strip()
