
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "daily_sales.csv"

FORECAST_PATH = (
    PROJECT_ROOT / "data" / "processed" / "sales_forecast.csv"
)

EVALUATION_PATH = (
    PROJECT_ROOT / "data" / "processed" / "forecast_evaluation.csv"
)


# --------------------------------------------------
# 2. CREATE FEATURES USING PREVIOUS SALES
# --------------------------------------------------

def create_feature_row(target_date, history, start_date):

    target_date = pd.Timestamp(target_date)

    return {
        "Day_Number": (target_date - start_date).days,
        "Day_Of_Week": target_date.day_of_week,
        "Month": target_date.month,
        "Day_Of_Year": target_date.day_of_year,
        "Is_Weekend": int(target_date.day_of_week >= 5),

        # Previous sales values
        "Lag_1": history[-1],
        "Lag_7": history[-7],
        "Lag_14": history[-14],

        # Previous sales averages
        "Rolling_Mean_7": np.mean(history[-7:]),
        "Rolling_Mean_14": np.mean(history[-14:])
    }


# --------------------------------------------------
# 3. CREATE HISTORICAL TRAINING FEATURES
# --------------------------------------------------

def create_training_features(df):

    revenue = df["Daily_Revenue"].tolist()

    start_date = df["Order_Date"].min()

    rows = []

    # Start at day 14 because we need 14 previous days
    for i in range(14, len(df)):

        features = create_feature_row(
            df.loc[i, "Order_Date"],
            revenue[:i],
            start_date
        )

        features["Target_Index"] = i
        rows.append(features)

    return pd.DataFrame(rows)


# --------------------------------------------------
# 4. GENERATE RECURSIVE FORECASTS
# --------------------------------------------------

def generate_recursive_forecast(
    model,
    initial_history,
    future_dates,
    start_date
):

    history = list(initial_history)

    predictions = []

    for future_date in future_dates:

        features = create_feature_row(
            future_date,
            history,
            start_date
        )

        input_data = pd.DataFrame([features])

        predicted_revenue = model.predict(input_data)[0]

        predictions.append(predicted_revenue)

        # Add prediction to history for the next forecast day
        history.append(predicted_revenue)

    return np.array(predictions)


# --------------------------------------------------
# 5. TRAIN AND EVALUATE FORECASTING MODEL
# --------------------------------------------------

def train_sales_forecast():

    # Load data
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Daily sales file not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    required_columns = ["Order_Date", "Daily_Revenue"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"Required column missing: {column}"
            )

    df["Order_Date"] = pd.to_datetime(
        df["Order_Date"],
        errors="coerce"
    )

    df["Daily_Revenue"] = pd.to_numeric(
        df["Daily_Revenue"],
        errors="coerce"
    )

    if df[required_columns].isna().any().any():
        raise ValueError(
            "Invalid or missing dates/revenue values found."
        )

    df = df.sort_values("Order_Date").reset_index(drop=True)

    if df["Order_Date"].duplicated().any():
        raise ValueError(
            "Duplicate dates found. Daily sales must have one row per day."
        )

    if len(df) < 60:
        raise ValueError(
            "At least 60 days of sales data is required."
        )

    # Check for missing dates
    date_differences = df["Order_Date"].diff().dropna()

    if not (date_differences == pd.Timedelta(days=1)).all():
        raise ValueError(
            "Missing dates found. Please check daily_sales.csv."
        )

    print("Daily sales data loaded!")
    print("Total records:", len(df))

    # Create historical features
    feature_data = create_training_features(df)

    features = [
        "Day_Number",
        "Day_Of_Week",
        "Month",
        "Day_Of_Year",
        "Is_Weekend",
        "Lag_1",
        "Lag_7",
        "Lag_14",
        "Rolling_Mean_7",
        "Rolling_Mean_14"
    ]

    # Keep the last 30 days for testing
    split_index = len(df) - 30

    train_data = feature_data[
        feature_data["Target_Index"] < split_index
    ]

    X_train = train_data[features]

    y_train = df["Daily_Revenue"].iloc[
        14:split_index
    ]

    if len(X_train) == 0:
        raise ValueError("Not enough training data.")

    # Train Random Forest
    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=8,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    print("\nRandom Forest model training completed!")

    # --------------------------------------------------
    # 6. TEST THE MODEL ON THE LAST 30 DAYS
    # --------------------------------------------------

    test_dates = df["Order_Date"].iloc[split_index:]

    initial_history = df["Daily_Revenue"].iloc[
        :split_index
    ].tolist()

    predictions = generate_recursive_forecast(
        model,
        initial_history,
        test_dates,
        df["Order_Date"].min()
    )

    actual_values = df["Daily_Revenue"].iloc[
        split_index:
    ].values

    # Calculate model performance
    mae = mean_absolute_error(
        actual_values,
        predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            actual_values,
            predictions
        )
    )

    # --------------------------------------------------
    # 7. COMPARE AGAINST A SIMPLE BASELINE
    # --------------------------------------------------

    # Baseline: repeat the previous week's sales pattern
    baseline_history = initial_history.copy()

    baseline_predictions = []

    for _ in range(30):

        baseline_value = baseline_history[-7]

        baseline_predictions.append(baseline_value)

        baseline_history.append(baseline_value)

    baseline_predictions = np.array(
        baseline_predictions
    )

    baseline_mae = mean_absolute_error(
        actual_values,
        baseline_predictions
    )

    baseline_rmse = np.sqrt(
        mean_squared_error(
            actual_values,
            baseline_predictions
        )
    )

    print("\n========== MODEL EVALUATION ==========")

    print(f"Random Forest MAE: {mae:,.2f}")
    print(f"Random Forest RMSE: {rmse:,.2f}")

    print(f"\nBaseline MAE: {baseline_mae:,.2f}")
    print(f"Baseline RMSE: {baseline_rmse:,.2f}")

    if mae < baseline_mae:
        print(
            "\nRandom Forest performs better than the baseline "
            "based on MAE."
        )
    else:
        print(
            "\nRandom Forest does not outperform the baseline "
            "based on MAE."
        )

    # Save actual vs predicted results
    evaluation_results = pd.DataFrame({
        "Date": test_dates.values,
        "Actual_Revenue": actual_values,
        "Predicted_Revenue": predictions.round(2),
        "Baseline_Revenue": baseline_predictions.round(2)
    })

    evaluation_results.to_csv(
        EVALUATION_PATH,
        index=False
    )

    print("\nActual vs Predicted Revenue:")
    print(evaluation_results.head(10).to_string(index=False))

    # --------------------------------------------------
    # 8. TRAIN FINAL MODEL USING ALL AVAILABLE DATA
    # --------------------------------------------------

    final_model = RandomForestRegressor(
        n_estimators=200,
        max_depth=8,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    final_model.fit(
        feature_data[features],
        df["Daily_Revenue"].iloc[14:]
    )

    # --------------------------------------------------
    # 9. PREDICT THE NEXT 30 DAYS AFTER DATASET END
    # --------------------------------------------------

    last_date = df["Order_Date"].max()

    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1),
        periods=30,
        freq="D"
    )

    future_predictions = generate_recursive_forecast(
        final_model,
        df["Daily_Revenue"].tolist(),
        future_dates,
        df["Order_Date"].min()
    )

    forecast_results = pd.DataFrame({
        "Date": future_dates,
        "Predicted_Revenue": future_predictions.round(2)
    })

    # Save forecast
    forecast_results.to_csv(
        FORECAST_PATH,
        index=False
    )

    print("\n========== NEXT 30 DAYS FORECAST ==========")

    print(
        forecast_results.head(10).to_string(index=False)
    )

    print("\nForecast saved to:", FORECAST_PATH)
    print("Evaluation saved to:", EVALUATION_PATH)


# --------------------------------------------------
# 10. RUN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":
    train_sales_forecast()
