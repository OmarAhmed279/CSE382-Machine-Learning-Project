import pandas as pd
import matplotlib.pyplot as plt


def print_header(title):
    print("\n" + "=" * 50)
    print(f"  {title}")
    print("=" * 50)


def process_and_correlate(df, name):
    print_header(f"EDA: {name}")
    print(f"Total rows: {len(df)}")

    # Missing Data check
    missing = df.isnull().sum()
    missing = missing[missing > 0].sort_values()
    print("\nMissing Data (>0):")
    if not missing.empty:
        for col, count in missing.items():
            print(f"  - {col}: {count} missing ({(count / len(df)) * 100:.2f}%)")
    else:
        print("  None")

    # Correlations
    df_encoded = pd.get_dummies(df, drop_first=True)
    correlations = df_encoded.corr()['IsCanceled'].drop('IsCanceled')
    top_10 = correlations.abs().sort_values(ascending=False).head(10).index

    print("\nTop 10 Predictors of Cancellation:")
    for col in top_10:
        val = correlations[col]
        print(f"  {col:.<40} {val:+.4f}")

    return correlations[top_10]


def analyze_duplicates(df_raw):
    print_header("DUPLICATE & GROUP SEGMENT ANALYSIS")

    raw_count = len(df_raw)
    df_dedup = df_raw.drop_duplicates()
    dup_count = raw_count - len(df_dedup)

    dups = df_raw[df_raw.duplicated(keep=False)]

    print(f"Original Rows : {raw_count}")
    print(f"Unique Rows   : {len(df_dedup)}")
    print(f"Duplicate Rows: {dup_count} ({(dup_count / raw_count) * 100:.2f}%)")
    print(f"Rows in Duplication Pools: {len(dups)}")

    print("\nMarket Segment Breakdown (Within Duplicates):")
    seg_counts = dups['MarketSegment'].value_counts()
    for seg, count in seg_counts.items():
        print(f"  - {seg}: {count} entries ({(count / len(dups)) * 100:.2f}%)")

    print("\nDistribution Channel Breakdown (Within Duplicates):")
    chan_counts = dups['DistributionChannel'].value_counts()
    for chan, count in chan_counts.items():
        print(f"  - {chan}: {count} entries ({(count / len(dups)) * 100:.2f}%)")

    return df_dedup


def main():
    file_path = r'C:\Users\DELL\CSE382-Machine-Learning-Project\data\H2.csv'
    print("Loading data...")
    df_raw = pd.read_csv(file_path)

    # Clean dirty NULL strings
    df_raw['Company'] = pd.to_numeric(df_raw['Company'], errors='coerce')

    # Run Duplicate & Group Analysis
    df_dedup = analyze_duplicates(df_raw)

    print("\nMarket Segment Breakdown (In Cleaned/Unduplicated Data):")
    clean_seg_counts = df_dedup['MarketSegment'].value_counts()
    for seg, count in clean_seg_counts.items():
        print(f"  - {seg}: {count} entries ({(count / len(df_dedup)) * 100:.2f}%)")
    # Handle Leakage columns
    leaky_cols = ['ReservationStatus', 'ReservationStatusDate', 'AssignedRoomType', 'BookingChanges',
                  'DaysInWaitingList']
    df_clean_raw = df_raw.drop(columns=[col for col in leaky_cols if col in df_raw.columns])
    df_clean_dedup = df_dedup.drop(columns=[col for col in leaky_cols if col in df_dedup.columns])

    # Run comparative EDA
    corr_raw = process_and_correlate(df_clean_raw, "WITH Duplicates Kept")
    corr_dedup = process_and_correlate(df_clean_dedup, "WITHOUT Duplicates (Dropped)")

    # Clean Side-by-Side Visualization
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    corr_raw.sort_values().plot(kind='barh', color='#d62728', ax=ax1)
    ax1.set_title('Top Predictors (WITH Duplicates)', fontsize=12, fontweight='bold')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)

    corr_dedup.sort_values().plot(kind='barh', color='#1f77b4', ax=ax2)
    ax2.set_title('Top Predictors (WITHOUT Duplicates)', fontsize=12, fontweight='bold')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)

    plt.tight_layout()
    plt.show(block=True)


if __name__ == '__main__':
    main()