import pandas as pd
import matplotlib.pyplot as plt

def process_and_correlate(df, name):
    print("\n" + "=" * 50)
    print(f"--- EDA: {name} ---")
    print("=" * 50)
    print(f"Total rows: {len(df)}")

    # Missing Data
    missing = df.isnull().sum()
    missing = missing[missing > 0].sort_values()
    print("\nMissing Data:")
    if not missing.empty:
        for col, count in missing.items():
            print(f"  {col}: {count} missing ({(count / len(df)) * 100:.2f}%)")
    else:
        print("  No missing data found.")

    # Encoding and Correlation
    df_encoded = pd.get_dummies(df, drop_first=True)
    correlations = df_encoded.corr()['IsCanceled'].drop('IsCanceled')

    # Top 20 features by absolute value
    top_20_abs_index = correlations.abs().sort_values(ascending=False).head(20).index
    top_20_sorted = correlations[top_20_abs_index]

    print("\nTop 20 Predictors of Cancellation:")
    for col, val in top_20_sorted.items():
        print(f"  {col:.<45} {val:.4f}")

    return top_20_sorted


def analyze_company_duplicates(df_raw):
    """Checks if duplicate rows are driven by corporate company IDs."""
    print("\n--- COMPANY DUPLICATE CHECK ---")

    # Isolate all rows that are part of a duplicate group
    dups = df_raw[df_raw.duplicated(keep=False)]

    if len(dups) == 0:
        print("No duplicate rows found.")
        return

    has_company = dups['Company'].notna().sum()
    no_company = dups['Company'].isna().sum()

    print(f"Total rows involved in duplication: {len(dups)}")
    print(f"  - Associated with a Company ID: {has_company} ({(has_company / len(dups)) * 100:.2f}%)")
    print(f"  - No Company ID (Individual/Other): {no_company} ({(no_company / len(dups)) * 100:.2f}%)")

    print("\nTop Company IDs driving duplicate rows:")
    top_companies = dups['Company'].value_counts().head(5)
    if not top_companies.empty:
        for comp_id, count in top_companies.items():
            print(f"  Company {int(comp_id)}: {count} entries")
    else:
        print("  No specific company IDs found in duplicates.")


def main():
    file_path = r'C:\Users\DELL\CSE382-Machine-Learning-Project\data\H2.csv'
    print("Loading data...")
    df_raw = pd.read_csv(file_path)

    # --- FIX DIRTY DATA (The 'NULL' strings in Company column) ---
    df_raw['Company'] = pd.to_numeric(df_raw['Company'], errors='coerce')

    # --- CALCULATE DUPLICATES ---
    raw_count = len(df_raw)
    df_dedup = df_raw.drop_duplicates()
    dedup_count = len(df_dedup)
    dup_count = raw_count - dedup_count
    dup_pct = (dup_count / raw_count) * 100

    print("\n--- DUPLICATE ANALYSIS ---")
    print(f"Original Rows: {raw_count}")
    print(f"Duplicate Rows Dropped: {dup_count}")
    print(f"Percentage of Duplicates: {dup_pct:.2f}%")
    print(f"Remaining Rows: {dedup_count}")

    # --- RUN COMPANY CHECK ON DUPLICATES ---
    analyze_company_duplicates(df_raw)

    # --- HANDLE LEAKAGE (Drop from raw data before analysis) ---
    leaky_cols = [
        'ReservationStatus', 'ReservationStatusDate', 'AssignedRoomType',
        'BookingChanges', 'DaysInWaitingList'
    ]
    df_raw = df_raw.drop(columns=[col for col in leaky_cols if col in df_raw.columns])
    df_dedup = df_dedup.drop(columns=[col for col in leaky_cols if col in df_dedup.columns])

    # --- RUN EDA ON BOTH ---
    corr_raw = process_and_correlate(df_raw, "WITH DUPLICATES (Original Data)")
    corr_dedup = process_and_correlate(df_dedup, "WITHOUT DUPLICATES (Cleaned Data)")

    # --- VISUALIZE COMPARISON SIDE-BY-SIDE ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

    corr_raw_plot = corr_raw.sort_values()
    colors1 = ['#2ca02c' if val < 0 else '#d62728' for val in corr_raw_plot.values]
    corr_raw_plot.plot(kind='barh', color=colors1, ax=ax1)
    ax1.set_title('Top Predictors (WITH Duplicates)', fontsize=14, pad=15)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.grid(axis='x', linestyle='--', alpha=0.5)

    corr_dedup_plot = corr_dedup.sort_values()
    colors2 = ['#2ca02c' if val < 0 else '#d62728' for val in corr_dedup_plot.values]
    corr_dedup_plot.plot(kind='barh', color=colors2, ax=ax2)
    ax2.set_title('Top Predictors (WITHOUT Duplicates)', fontsize=14, pad=15)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.grid(axis='x', linestyle='--', alpha=0.5)

    plt.tight_layout()
    print("\nDisplaying comparison graph... (Close window to end the script)")
    plt.show(block=True)


if __name__ == '__main__':
    main()