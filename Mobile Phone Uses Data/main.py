"""
Phone Usage in India - Age Group Explorer
-----------------------------------------
Enter an age and get all the info for that age group from the dataset.

Install requirements:
    pip install kagglehub pandas
"""

import os
import glob

import kagglehub
import pandas as pd

# Age groups: (label, min_age, max_age)
AGE_GROUPS = [
    ("Under 18", 0, 17),
    ("18-24", 18, 24),
    ("25-34", 25, 34),
    ("35-44", 35, 44),
    ("45-54", 45, 54),
    ("55-64", 55, 64),
    ("65+", 65, 200),
]


def load_data():
    """Download the dataset (cached after first time) and load the CSV."""
    path = kagglehub.dataset_download("akashsharma0105/phone-usage-in-india")
    print("Path to dataset files:", path)

    csv_files = glob.glob(os.path.join(path, "**", "*.csv"), recursive=True)
    if not csv_files:
        raise FileNotFoundError("No CSV file found in the downloaded dataset.")

    df = pd.read_csv(csv_files[0])
    df.columns = [c.strip() for c in df.columns]
    return df


def find_age_column(df):
    """Find the column that holds age."""
    for col in df.columns:
        if "age" in col.lower() and pd.api.types.is_numeric_dtype(df[col]):
            return col
    raise KeyError(f"Could not find an Age column. Columns are: {list(df.columns)}")


def get_age_group(age):
    for label, low, high in AGE_GROUPS:
        if low <= age <= high:
            return label, low, high
    return None


def show_group_info(df, age_col, age):
    group = get_age_group(age)
    if group is None:
        print("Please enter a valid age.")
        return
    label, low, high = group

    subset = df[(df[age_col] >= low) & (df[age_col] <= high)]

    print("\n" + "=" * 60)
    print(f"Age entered : {age}")
    print(f"Age group   : {label}")
    print(f"Records     : {len(subset)} of {len(df)} ({len(subset) / len(df) * 100:.1f}%)")
    print("=" * 60)

    if subset.empty:
        print("No data found for this age group.")
        return

    # ---- Numeric columns ----
    num_cols = [
        c for c in subset.select_dtypes(include="number").columns
        if c != age_col and "id" not in c.lower()
    ]
    if num_cols:
        print("\n--- Numeric Stats (group average vs. overall average) ---")
        stats = pd.DataFrame({
            "Group Avg": subset[num_cols].mean(),
            "Overall Avg": df[num_cols].mean(),
            "Median": subset[num_cols].median(),
            "Min": subset[num_cols].min(),
            "Max": subset[num_cols].max(),
        }).round(2)
        print(stats.to_string())

    # ---- Categorical columns ----
    cat_cols = [
        c for c in subset.select_dtypes(exclude="number").columns
        if "id" not in c.lower() and subset[c].nunique() <= 30
    ]
    for col in cat_cols:
        print(f"\n--- {col} ---")
        dist = subset[col].value_counts(normalize=True).mul(100).round(1)
        for value, pct in dist.items():
            print(f"  {value}: {pct}%")

    # ---- Raw data option ----
    show = input("\nShow raw rows for this group? (y/n): ").strip().lower()
    if show == "y":
        print(subset.to_string(index=False))

    save = input("Save this group's data to a CSV? (y/n): ").strip().lower()
    if save == "y":
        fname = f"age_group_{label.replace(' ', '_').replace('+', 'plus')}.csv"
        subset.to_csv(fname, index=False)
        print(f"Saved to {fname}")


def main():
    df = load_data()
    age_col = find_age_column(df)

    print(f"\nLoaded {len(df)} rows. Columns: {list(df.columns)}")
    print(f"Ages in data range from {df[age_col].min()} to {df[age_col].max()}.")

    while True:
        text = input("\nEnter an age (or 'q' to quit): ").strip()
        if text.lower() in ("q", "quit", "exit"):
            print("Bye!")
            break
        if not text.isdigit():
            print("Please enter a whole number like 25.")
            continue
        show_group_info(df, age_col, int(text))


if __name__ == "__main__":
    main()
