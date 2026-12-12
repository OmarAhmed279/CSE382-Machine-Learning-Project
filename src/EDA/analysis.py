from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def section(num: int, title: str) -> None:
    print("\n" + "=" * 72)
    print(f"STAGE {num}: {title.upper()}")
    print("=" * 72)


def stage_1_integrity_and_missing(df: pd.DataFrame) -> pd.DataFrame:
    section(1, "Dataset Integrity, Target Balance & Missing Values")

    df = df.replace(r"^\s*NULL\s*$", np.nan, regex=True)
    print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")

    target_counts = df["IsCanceled"].value_counts()
    target_pct = df["IsCanceled"].value_counts(normalize=True) * 100
    print("\nTarget Distribution (IsCanceled):")
    print(f"  0 (Not Canceled): {target_counts[0]:,} ({target_pct[0]:.2f}%)")
    print(f"  1 (Canceled)    : {target_counts[1]:,} ({target_pct[1]:.2f}%)")

    missing = df.isnull().sum()
    missing = missing[missing > 0].sort_values(ascending=False)
    print("\nMissing Value Audit (Count & % of rows that are NULL/blank):")
    for col, count in missing.items():
        pct = (count / len(df)) * 100
        print(f"  - {col:<10}: {count:>6,} ({pct:>5.2f}%)")

    return df


def stage_2_anomalies_and_outliers(df: pd.DataFrame) -> None:
    section(2, "Domain Anomalies & Outlier Audit")

    zero_guests = df[(df["Adults"] + df["Children"].fillna(0) + df["Babies"]) == 0]
    neg_adr = df[df["ADR"] < 0]
    zero_adr = df[df["ADR"] == 0]
    extreme_adr = df[df["ADR"] > 1000]

    print(f"  - Zero-guest rows (Adults+Children+Babies == 0): {len(zero_guests):,}")
    print(f"  - Negative ADR rows (ADR < 0)                 : {len(neg_adr):,}")
    print(f"  - Zero ADR rows (ADR == 0, e.g., Complementary): {len(zero_adr):,}")
    print(f"  - Extreme ADR outliers (ADR > 1,000)          : {len(extreme_adr):,} (Max ADR = {df['ADR'].max():.2f})")


def stage_3_duplicate_and_group_investigation(df: pd.DataFrame) -> None:
    section(3, "Duplicate Rows vs. Group & Allotment Booking Investigation")

    is_dup = df.duplicated(keep=False)
    unique_rows = len(df.drop_duplicates())
    dup_rows = len(df) - unique_rows

    print(f"Total Rows: {len(df):,} | Unique Rows: {unique_rows:,} | Redundant Rows: {dup_rows:,} ({dup_rows/len(df)*100:.2f}%)")
    print(f"Rows belonging to multi-row identical pools: {is_dup.sum():,}")

    df_tagged = df.copy()
    df_tagged["RowPool"] = np.where(is_dup, "Identical Multi-Row Pool", "Singleton Row")

    print("\nA. Cancellation Rate (%) by CustomerType & RowPool:")
    summary = (
        df_tagged.groupby(["CustomerType", "RowPool"])["IsCanceled"]
        .agg(Bookings="count", CancelRatePct=lambda s: round(s.mean() * 100, 2))
    )
    print(summary)

    print("\nB. MarketSegment x CustomerType inside Identical Multi-Row Pools:")
    dups = df[is_dup]
    print(pd.crosstab(dups["MarketSegment"], dups["CustomerType"], margins=True))


def stage_4_feature_signal(df: pd.DataFrame, output_dir: Path) -> None:
    section(4, "Feature Correlations & Signal Overview")

    # Exclude high-cardinality IDs/dates and ReservationStatus (identical to target) so real predictors show up
    drop_for_corr = ["Company", "Agent", "ReservationStatus", "ReservationStatusDate"]
    df_corr_base = df.drop(columns=[c for c in drop_for_corr if c in df.columns])

    corr_full = pd.get_dummies(df_corr_base, drop_first=True).corr()["IsCanceled"].drop("IsCanceled")
    top_10 = corr_full.abs().sort_values(ascending=False).head(10).index

    df_dedup_base = df_corr_base.loc[df.drop_duplicates().index]
    corr_dedup = pd.get_dummies(df_dedup_base, drop_first=True).corr()["IsCanceled"].drop("IsCanceled")

    print("Top 10 Linear Correlations with IsCanceled (Full vs. Deduplicated):")
    for feat in top_10:
        print(f"  - {feat:<35}: Full = {corr_full[feat]:+.4f} | Deduplicated = {corr_dedup.get(feat, 0):+.4f}")

    output_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle("H2 City Hotel — Structured EDA Summary", fontsize=14, fontweight="bold")

    comp_df = pd.DataFrame({"Full H2 (79.3k)": corr_full[top_10], "Deduplicated (53.4k)": corr_dedup[top_10]})
    comp_df.iloc[::-1].plot(kind="barh", ax=axes[0, 0], color=["#1f77b4", "#ff7f0e"])
    axes[0, 0].set_title("1. Top 10 Correlations: Full vs. Deduplicated")
    axes[0, 0].axvline(0, color="black", linewidth=0.8)

    dep_rates = df.groupby("DepositType")["IsCanceled"].mean() * 100
    dep_rates.plot(kind="bar", ax=axes[0, 1], color="#2ca02c", rot=0)
    axes[0, 1].set_title("2. Cancellation Rate (%) by Deposit Type")
    axes[0, 1].set_ylabel("Cancellation Rate (%)")

    is_dup = df.duplicated(keep=False)
    pool_ct = (
        df.assign(Pool=np.where(is_dup, "Multi-Row Pool", "Singleton"))
        .groupby(["CustomerType", "Pool"])["IsCanceled"]
        .mean()
        .unstack()
        * 100
    )
    pool_ct.plot(kind="bar", ax=axes[1, 0], rot=15, color=["#d62728", "#9467bd"])
    axes[1, 0].set_title("3. Cancellation Rate: Multi-Row Pools vs. Singletons")
    axes[1, 0].set_ylabel("Cancellation Rate (%)")

    df[df["IsCanceled"] == 0]["LeadTime"].plot(
        kind="hist", bins=40, alpha=0.6, label="Not Canceled (0)", ax=axes[1, 1], density=True
    )
    df[df["IsCanceled"] == 1]["LeadTime"].plot(
        kind="hist", bins=40, alpha=0.6, label="Canceled (1)", ax=axes[1, 1], density=True
    )
    axes[1, 1].set_title("4. LeadTime Density by Cancellation Outcome")
    axes[1, 1].set_xlabel("LeadTime (Days)")
    axes[1, 1].legend()

    for ax in axes.flat:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    plt.tight_layout()
    fig_path = output_dir / "eda_structured_summary.png"
    plt.savefig(fig_path, dpi=200)
    print(f"\nSaved structured EDA figure to: {fig_path}")
    plt.show()


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    data_path = project_root / "data" / "H2.csv"
    output_dir = project_root / "Outputs"

    df_raw = pd.read_csv(data_path)
    df_parsed = stage_1_integrity_and_missing(df_raw)
    stage_2_anomalies_and_outliers(df_parsed)
    stage_3_duplicate_and_group_investigation(df_parsed)
    stage_4_feature_signal(df_parsed, output_dir)


if __name__ == "__main__":
    main()