
import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.database import get_connection
from src.rag_ui import render_rag_section
from agents.supervisor import run_supervisor


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Business Intelligence Platform",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Business Intelligence Platform")
st.subheader("Sales Performance & Business Analytics")

st.markdown("---")


# --------------------------------------------------
# LOAD DATA FROM SQL SERVER
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_sales_data():

    connection = get_connection()

    try:
        query = """
            SELECT
                Order_ID,
                Order_Date,
                Product,
                Region,
                Quantity,
                Unit_Price,
                Revenue,
                Customer_ID
            FROM dbo.vw_CleanSalesData
        """

        df = pd.read_sql_query(query, connection)

    finally:
        connection.close()

    return df


try:
    df = load_sales_data()

    if df.empty:
        st.warning("No sales data found in the database.")
        st.stop()

except Exception as error:
    st.error(f"Unable to load data: {error}")
    st.stop()


# --------------------------------------------------
# CALCULATE BUSINESS KPIs
# --------------------------------------------------

total_revenue = df["Revenue"].sum()
total_quantity = df["Quantity"].sum()
total_orders = df["Order_ID"].nunique()
total_products = df["Product"].nunique()

product_revenue = (
    df.groupby("Product")["Revenue"]
    .sum()
    .sort_values(ascending=False)
)

region_revenue = (
    df.groupby("Region")["Revenue"]
    .sum()
    .sort_values(ascending=False)
)

top_product = product_revenue.idxmax()
top_region = region_revenue.idxmax()


# --------------------------------------------------
# DISPLAY KPI CARDS
# --------------------------------------------------

st.header("Business Performance Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"{total_revenue:,.0f}"
)

col2.metric(
    "Quantity Sold",
    f"{total_quantity:,}"
)

col3.metric(
    "Unique Orders",
    f"{total_orders:,}"
)

col4.metric(
    "Products",
    f"{total_products:,}"
)

st.markdown("---")


# --------------------------------------------------
# TOP-PERFORMING BUSINESS AREAS
# --------------------------------------------------

st.header("Business Highlights")

col1, col2 = st.columns(2)

col1.success(
    f"Top Product: {top_product} "
    f"({product_revenue.max():,.0f} revenue)"
)

col2.info(
    f"Top Region: {top_region} "
    f"({region_revenue.max():,.0f} revenue)"
)

st.markdown("---")



# --------------------------------------------------
# MACHINE LEARNING SALES FORECAST
# --------------------------------------------------

st.header("🤖 AI Sales Forecast")

st.write(
    "Historical sales performance, model evaluation, "
    "and predicted revenue for the next 30 days."
)

daily_sales_path = (
    PROJECT_ROOT / "data" / "processed" / "daily_sales.csv"
)

forecast_path = (
    PROJECT_ROOT / "data" / "processed" / "sales_forecast.csv"
)

evaluation_path = (
    PROJECT_ROOT / "data" / "processed" / "forecast_evaluation.csv"
)

try:
    historical_df = pd.read_csv(daily_sales_path)
    forecast_df = pd.read_csv(forecast_path)
    evaluation_df = pd.read_csv(evaluation_path)

    # Convert date columns
    historical_df["Order_Date"] = pd.to_datetime(
        historical_df["Order_Date"]
    )

    forecast_df["Date"] = pd.to_datetime(
        forecast_df["Date"]
    )

    evaluation_df["Date"] = pd.to_datetime(
        evaluation_df["Date"]
    )

    if forecast_df.empty:
        st.warning("The forecast file contains no predictions.")

    else:

        # --------------------------------------------------
        # 1. FUTURE FORECAST SUMMARY
        # --------------------------------------------------

        st.subheader("Next 30 Days Forecast Summary")

        total_forecast = forecast_df["Predicted_Revenue"].sum()
        average_forecast = forecast_df["Predicted_Revenue"].mean()
        highest_forecast = forecast_df["Predicted_Revenue"].max()

        forecast_col1, forecast_col2, forecast_col3 = st.columns(3)

        forecast_col1.metric(
            "30-Day Predicted Revenue",
            f"{total_forecast:,.0f}"
        )

        forecast_col2.metric(
            "Average Daily Forecast",
            f"{average_forecast:,.0f}"
        )

        forecast_col3.metric(
            "Highest Predicted Daily Revenue",
            f"{highest_forecast:,.0f}"
        )

        # --------------------------------------------------
        # 2. HISTORICAL SALES + FUTURE FORECAST CHART
        # --------------------------------------------------

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=historical_df["Order_Date"],
                y=historical_df["Daily_Revenue"],
                mode="lines",
                name="Historical Actual Revenue"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=forecast_df["Date"],
                y=forecast_df["Predicted_Revenue"],
                mode="lines+markers",
                name="Predicted Revenue",
                line=dict(dash="dash")
            )
        )

        fig.update_layout(
            title="Historical Sales vs 30-Day Revenue Forecast",
            xaxis_title="Date",
            yaxis_title="Revenue",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

        # --------------------------------------------------
        # 3. MODEL PERFORMANCE EVALUATION
        # --------------------------------------------------

        st.markdown("---")
        st.subheader("📊 Forecast Model Performance Evaluation")

        required_columns = [
            "Date",
            "Actual_Revenue",
            "Predicted_Revenue",
            "Baseline_Revenue"
        ]

        if all(
            column in evaluation_df.columns
            for column in required_columns
        ) and not evaluation_df.empty:

            actual = evaluation_df["Actual_Revenue"]
            predicted = evaluation_df["Predicted_Revenue"]
            baseline = evaluation_df["Baseline_Revenue"]

            # Mean Absolute Error
            rf_mae = (actual - predicted).abs().mean()
            baseline_mae = (actual - baseline).abs().mean()

            # Root Mean Squared Error
            rf_rmse = (((actual - predicted) ** 2).mean()) ** 0.5
            baseline_rmse = (((actual - baseline) ** 2).mean()) ** 0.5

            # Relative reduction in MAE
            if baseline_mae != 0:
                mae_reduction = (
                    (baseline_mae - rf_mae) / baseline_mae
                ) * 100
            else:
                mae_reduction = None

            st.write(
                "The following metrics compare Random Forest predictions "
                "with actual revenue and a seasonal-naive baseline "
                "on the final historical evaluation period."
            )

            metric_col1, metric_col2 = st.columns(2)

            metric_col1.metric(
                "Random Forest MAE",
                f"{rf_mae:,.2f}"
            )

            metric_col2.metric(
                "Baseline MAE",
                f"{baseline_mae:,.2f}"
            )

            metric_col3, metric_col4 = st.columns(2)

            metric_col3.metric(
                "Random Forest RMSE",
                f"{rf_rmse:,.2f}"
            )

            metric_col4.metric(
                "Baseline RMSE",
                f"{baseline_rmse:,.2f}"
            )

            if mae_reduction is not None:
                st.metric(
                    "MAE Reduction Compared with Baseline",
                    f"{mae_reduction:.2f}%"
                )

            if rf_mae < baseline_mae:
                st.success(
                    "Random Forest achieved a lower MAE than the baseline "
                    "on this evaluation period."
                )
            elif rf_mae > baseline_mae:
                st.warning(
                    "The baseline achieved a lower MAE than Random Forest "
                    "on this evaluation period."
                )
            else:
                st.info(
                    "Both models achieved the same MAE "
                    "on this evaluation period."
                )

            # --------------------------------------------------
            # 4. ACTUAL VS PREDICTED REVENUE CHART
            # --------------------------------------------------

            st.subheader("Actual vs Predicted Revenue")

            evaluation_fig = go.Figure()

            evaluation_fig.add_trace(
                go.Scatter(
                    x=evaluation_df["Date"],
                    y=evaluation_df["Actual_Revenue"],
                    mode="lines+markers",
                    name="Actual Revenue"
                )
            )

            evaluation_fig.add_trace(
                go.Scatter(
                    x=evaluation_df["Date"],
                    y=evaluation_df["Predicted_Revenue"],
                    mode="lines+markers",
                    name="Random Forest Prediction"
                )
            )

            evaluation_fig.add_trace(
                go.Scatter(
                    x=evaluation_df["Date"],
                    y=evaluation_df["Baseline_Revenue"],
                    mode="lines",
                    name="Baseline Prediction",
                    line=dict(dash="dash")
                )
            )

            evaluation_fig.update_layout(
                title="30-Day Historical Forecast Evaluation",
                xaxis_title="Evaluation Date",
                yaxis_title="Revenue",
                hovermode="x unified"
            )

            st.plotly_chart(
                evaluation_fig,
                width="stretch"
            )

            # --------------------------------------------------
            # 5. EVALUATION DETAILS TABLE
            # --------------------------------------------------

            st.subheader("Forecast Evaluation Details")

            st.dataframe(
                evaluation_df,
                width="stretch"
            )

        else:
            st.warning(
                "Forecast evaluation data is missing required columns "
                "or contains no records. Run forecasting.py again."
            )

        # --------------------------------------------------
        # 6. FUTURE FORECAST TABLE
        # --------------------------------------------------

        st.markdown("---")

        st.subheader("Next 30 Days Forecast Details")

        st.dataframe(
            forecast_df,
            width="stretch"
        )

except FileNotFoundError:
    st.warning(
        "Forecast files not found. "
        "Please run python src/forecasting.py first."
    )

except Exception as error:
    st.error(f"Unable to display sales forecast: {error}")


# --------------------------------------------------
# REVENUE ANALYSIS
# --------------------------------------------------

st.header("Revenue Analysis")

col1, col2 = st.columns(2)

with col1:

    product_df = product_revenue.reset_index()

    product_df.columns = ["Product", "Revenue"]

    product_chart = px.bar(
        product_df,
        x="Product",
        y="Revenue",
        title="Revenue by Product",
        text_auto=".2s"
    )

    st.plotly_chart(
        product_chart,
        width="stretch"
    )


# --------------------------------------------------
# REVENUE BY REGION
# --------------------------------------------------

with col2:

    region_df = region_revenue.reset_index()

    region_df.columns = ["Region", "Revenue"]

    region_chart = px.bar(
        region_df,
        x="Region",
        y="Revenue",
        title="Revenue by Region",
        text_auto=".2s"
    )

    st.plotly_chart(
        region_chart,
        width="stretch"
    )


st.markdown("---")


# --------------------------------------------------
# SALES DATA TABLE
# --------------------------------------------------

st.header("Cleaned Sales Data")

st.dataframe(
    df,
    width="stretch"
)


# --------------------------------------------------
# DATA SUMMARY
# --------------------------------------------------

st.markdown("---")

st.header("Dataset Summary")

summary_col1, summary_col2, summary_col3 = st.columns(3)

summary_col1.metric("Total Records", len(df))

summary_col2.metric(
    "Missing Customer IDs",
    int(df["Customer_ID"].isna().sum())
)

summary_col3.metric(
    "Total Revenue",
    f"{total_revenue:,.0f}"
)


# --------------------------------------------------
# AI DOCUMENT CHATBOT - RAG
# --------------------------------------------------

st.markdown("---")

render_rag_section()


# --------------------------------------------------
# AI MULTI-AGENT BUSINESS ASSISTANT
# --------------------------------------------------

st.markdown("---")

st.header("🧠 AI Multi-Agent Business Assistant")

st.write(
    "Ask business questions in normal English. "
    "The Supervisor Agent will automatically select "
    "and execute the appropriate AI agent."
)

user_question = st.text_input(
    "Enter your business question:",
    placeholder="Example: Which product generated the highest revenue?",
    key="multi_agent_question"
)

if st.button("Ask AI Assistant", type="primary"):

    if user_question.strip():

        with st.spinner(
            "AI Supervisor is selecting an agent and analysing your question..."
        ):

            try:

                answer = run_supervisor(user_question)

                st.success("Analysis completed!")

                st.subheader("AI Assistant Answer")

                st.write(answer)

            except Exception as error:

                st.error(
                    f"Unable to process your question: {error}"
                )

    else:

        st.warning("Please enter a business question.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.caption(
    "Data source: SQL Server | "
    "View: dbo.vw_CleanSalesData | "
    "Forecast: Random Forest | "
    "AI: Ollama Llama 3.2 | "
    "RAG: FAISS + Sentence Transformers | "
    "Dashboard refresh cache: 60 seconds"
)
