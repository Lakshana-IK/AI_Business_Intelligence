
import sys
from pathlib import Path
import pandas as pd

# Add the main project folder to Python's import path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data_profiler import profile_dataframe

df = pd.read_csv("data/raw/sales_data.csv")

report = profile_dataframe(df)

print("\n========== DATA PROFILING REPORT ==========")
print("Total Rows:", report["total_rows"])
print("Total Columns:", report["total_columns"])
print("\nMissing Values:", report["missing_values"])
print("Duplicate Rows:", report["duplicate_rows"])
print("\nData Types:", report["data_types"])
print("\nPotential Outliers:", report["potential_outliers"])
print("\nData Quality Score:", report["data_quality_score"])
print("===========================================")
