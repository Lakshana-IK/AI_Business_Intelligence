
import pandas as pd
import numpy as np


def profile_dataframe(df: pd.DataFrame) -> dict:
    """
    Analyze a business dataset and generate a data quality report.
    """

    # 1. Basic dataset information
    total_rows = len(df)
    total_columns = len(df.columns)

    # 2. Missing values
    missing_values = df.isnull().sum()
    missing_percentage = (missing_values / max(total_rows, 1)) * 100

    # 3. Duplicate records
    duplicate_rows = int(df.duplicated().sum())

    # 4. Column data types
    data_types = df.dtypes.astype(str).to_dict()

    # 5. Numeric column statistics
    numeric_summary = df.describe().to_dict()

    # 6. Detect potential outliers using the IQR method
    outliers = {}

    numeric_columns = df.select_dtypes(include=np.number).columns

    for column in numeric_columns:
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)

        IQR = Q3 - Q1

        lower_limit = Q1 - (1.5 * IQR)
        upper_limit = Q3 + (1.5 * IQR)

        outlier_count = (
            (df[column] < lower_limit) |
            (df[column] > upper_limit)
        ).sum()

        outliers[column] = int(outlier_count)

    # 7. Calculate a simple data quality score
    total_cells = total_rows * total_columns

    if total_cells == 0:
        quality_score = 100.0
    else:
        missing_count = int(missing_values.sum())

        missing_penalty = (missing_count / total_cells) * 100
        duplicate_penalty = (
            duplicate_rows / max(total_rows, 1)
        ) * 100

        quality_score = max(
            0.0,
            100.0 - missing_penalty - duplicate_penalty
        )

    # 8. Prepare the final report
    report = {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "missing_values": missing_values.to_dict(),
        "missing_percentage": missing_percentage.to_dict(),
        "duplicate_rows": duplicate_rows,
        "data_types": data_types,
        "numeric_summary": numeric_summary,
        "potential_outliers": outliers,
        "data_quality_score": round(quality_score, 2)
    }

    return report
