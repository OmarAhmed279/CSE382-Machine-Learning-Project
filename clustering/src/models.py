"""
CSE382 - Task C (Clustering) - Milestone 1: K-Means baseline on the City Hotel (H2) dataset.

Analysis point (leakage audit): clusters are discovered from information that is known
WHEN THE BOOKING IS MADE. Nothing that describes the outcome or what happens afterwards
is used, so the segments cannot be artificially tied to cancellation.

Excluded columns and why
------------------------
IsCanceled, ReservationStatus, ReservationStatusDate : the final outcome / future event.
DepositType      : 'Non Refund' bookings are ~99.8% canceled in H2 -> near-perfect proxy of the outcome.
AssignedRoomType : assigned at/after check-in (future information).
BookingChanges   : accumulates until check-in or cancellation (future information).
DaysInWaitingList: accumulates after the booking is made (future information).
Agent, Company   : high-cardinality IDs (224 / 208 levels; Company is ~95% NULL).
DistributionChannel : redundant with MarketSegment.
ArrivalDateYear / WeekNumber / DayOfMonth : sequence/calendar noise; seasonality is kept via month.
PreviousBookingsNotCanceled : redundant with IsRepeatedGuest, extremely skewed (max 72).
"""
import os
import warnings

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.metrics import (calinski_harabasz_score, davies_bouldin_score,
                             silhouette_score)
from sklearn.preprocessing import OneHotEncoder, StandardScaler

warnings.filterwarnings("ignore", category=FutureWarning)

RANDOM_STATE = 42
SILHOUETTE_SAMPLE = 10000          # silhouette is O(n^2) -> evaluate on a fixed random sample
K_RANGE = range(2, 11)
BASELINE_K = 8                     # scikit-learn's default n_clusters = "untuned" baseline
TOP_COUNTRIES = 5                  # Country: keep the top-N levels, group the rest as "Other"

MONTHS = {m: i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July",
     "August", "September", "October", "November", "December"], start=1)}

# Feature groups used by the preprocessing step
NUMERIC_SCALED = ["TotalNights_log", "Adults", "LeadTime_log", "ADR_clipped", "TotalOfSpecialRequests"]
BINARY = ["HasKids", "IsRepeatedGuest", "HasPreviousCancellation", "HasParking"]
CYCLIC = ["Month_sin", "Month_cos"]
CATEGORICAL = ["MarketSegment", "CustomerType", "Meal", "Country_grp"]


def load_data():
    """Loads the City Hotel dataset dynamically relative to this script's location."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(script_dir, "..", "data", "H2.csv")
    file_path = os.path.normpath(file_path)

    print(f"Loading dataset from: {file_path}...")
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Could not find {file_path}. Please check your folder structure.")

    df = pd.read_csv(file_path)
    print(f"Dataset loaded successfully. Initial shape: {df.shape}")
    return df


# ----------------------------------------------------------------------------------------
# Cleaning + feature construction (no statistics learned from the outcome)
# ----------------------------------------------------------------------------------------
def clean_and_engineer(df):
    """Returns (features_df, outcome_series).
    The outcome (IsCanceled) is returned separately and is ONLY used for post-hoc interpretation."""
    df = df.copy()

    # Text columns in the CSV are padded with spaces ('BB       ', 'No Deposit     ')
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].astype(str).str.strip()

    # Data-quality report
    print("\n--- Data quality ---")
    print(f"Duplicate rows: {df.duplicated().sum():,} (kept: they are genuine repeated bookings)")
    df["Country"] = df["Country"].replace({"nan": np.nan, "NULL": np.nan})
    print(f"Missing: Children={df['Children'].isna().sum()}, Country={df['Country'].isna().sum()}")

    # Missing values: Children -> 0 (mode, only 4 rows); Country -> 'Unknown'
    df["Children"] = df["Children"].fillna(0)
    df["Country"] = df["Country"].fillna("Unknown")

    # Invalid records: no guests or no nights cannot be a real stay
    guests = df["Adults"] + df["Children"] + df["Babies"]
    nights = df["StaysInWeekendNights"] + df["StaysInWeekNights"]
    invalid = (guests == 0) | (nights == 0)
    print(f"Invalid rows removed (0 guests or 0 nights): {invalid.sum()}")
    df = df.loc[~invalid].reset_index(drop=True)

    out = pd.DataFrame(index=df.index)
    out["TotalNights_log"] = np.log1p(df["StaysInWeekendNights"] + df["StaysInWeekNights"])
    out["Adults"] = df["Adults"].clip(upper=4)
    out["HasKids"] = ((df["Children"] + df["Babies"]) > 0).astype(int)
    out["LeadTime_log"] = np.log1p(df["LeadTime"])
    # ADR has extreme values (max 5400); cap at the 99.9th percentile (unsupervised statistic)
    out["ADR_clipped"] = df["ADR"].clip(lower=0, upper=df["ADR"].quantile(0.999))
    out["TotalOfSpecialRequests"] = df["TotalOfSpecialRequests"]
    out["IsRepeatedGuest"] = df["IsRepeatedGuest"]
    out["HasPreviousCancellation"] = (df["PreviousCancellations"] > 0).astype(int)
    out["HasParking"] = (df["RequiredCarParkingSpaces"] > 0).astype(int)

    # Cyclic encoding of the arrival month (December is next to January)
    month = df["ArrivalDateMonth"].map(MONTHS)
    out["Month_sin"] = np.sin(2 * np.pi * month / 12)
    out["Month_cos"] = np.cos(2 * np.pi * month / 12)

    out["MarketSegment"] = df["MarketSegment"]
    out["CustomerType"] = df["CustomerType"]
    out["Meal"] = df["Meal"]
    top = df["Country"].value_counts().head(TOP_COUNTRIES).index
    out["Country_grp"] = df["Country"].where(df["Country"].isin(top), "Other")

    # Human-readable columns for cluster interpretation (original units, not used for fitting)
    out["_Nights"] = df["StaysInWeekendNights"] + df["StaysInWeekNights"]
    out["_LeadTime"] = df["LeadTime"]
    out["_ADR"] = df["ADR"].clip(upper=df["ADR"].quantile(0.999))
    out["_Month"] = month

    return out, df["IsCanceled"]


def build_preprocessor():
    """Scale skewed numerics, one-hot encode categoricals, pass binary/cyclic columns through."""
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_SCALED),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL),
            ("pass", "passthrough", BINARY + CYCLIC),
        ]
    )


# ----------------------------------------------------------------------------------------
# Evaluation helpers
# ----------------------------------------------------------------------------------------
def evaluate(X, labels):
    return {
        "silhouette": silhouette_score(X, labels, sample_size=min(SILHOUETTE_SAMPLE, len(X)),
                                       random_state=RANDOM_STATE),
        "davies_bouldin": davies_bouldin_score(X, labels),
        "calinski_harabasz": calinski_harabasz_score(X, labels),
    }


def k_sweep(X):
    rows = []
    for k in K_RANGE:
        km = KMeans(n_clusters=k, init="k-means++", n_init=10, random_state=RANDOM_STATE)
        labels = km.fit_predict(X)
        m = evaluate(X, labels)
        rows.append({"k": k, "inertia": km.inertia_, **m})
        print(f"k={k:2d} | inertia={km.inertia_:>11,.0f} | silhouette={m['silhouette']:.4f} | "
              f"DB={m['davies_bouldin']:.4f} | CH={m['calinski_harabasz']:,.0f}")
    return pd.DataFrame(rows)


def plot_k_selection(sweep, out_path):
    fig, ax = plt.subplots(1, 3, figsize=(15, 4))
    ax[0].plot(sweep["k"], sweep["inertia"], "o-")
    ax[0].set(title="Elbow (inertia)", xlabel="k", ylabel="Inertia")
    ax[1].plot(sweep["k"], sweep["silhouette"], "o-", color="darkorange")
    ax[1].set(title="Silhouette (higher is better)", xlabel="k", ylabel="Silhouette")
    ax[2].plot(sweep["k"], sweep["davies_bouldin"], "o-", color="seagreen")
    ax[2].set(title="Davies-Bouldin (lower is better)", xlabel="k", ylabel="DB index")
    for a in ax:
        a.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_pca(X, labels, title, out_path):
    rng = np.random.RandomState(RANDOM_STATE)
    idx = rng.choice(len(X), size=min(15000, len(X)), replace=False)   # sample only for readability
    pca = PCA(n_components=2, random_state=RANDOM_STATE).fit(X)
    coords = pca.transform(X[idx])
    plt.figure(figsize=(8, 6))
    sc = plt.scatter(coords[:, 0], coords[:, 1], c=labels[idx], cmap="tab10", s=6, alpha=0.6)
    plt.title(title)
    plt.xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%} variance)")
    plt.ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%} variance)")
    plt.legend(*sc.legend_elements(), title="Cluster", loc="best", fontsize=8)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"PCA (2 comps) explains {pca.explained_variance_ratio_.sum():.1%} of the variance")


def profile_clusters(feat, labels, outcome):
    """Interpretable per-cluster summary in original units."""
    d = feat.copy()
    d["cluster"] = labels
    prof = d.groupby("cluster").agg(
        size=("cluster", "size"),
        nights=("_Nights", "mean"),
        lead_time=("_LeadTime", "mean"),
        adr=("_ADR", "mean"),
        adults=("Adults", "mean"),
        has_kids=("HasKids", "mean"),
        special_requests=("TotalOfSpecialRequests", "mean"),
        repeated_guest=("IsRepeatedGuest", "mean"),
        prev_cancel=("HasPreviousCancellation", "mean"),
        parking=("HasParking", "mean"),
    )
    prof["share_%"] = 100 * prof["size"] / len(d)
    for c in ["MarketSegment", "CustomerType", "Meal", "Country_grp"]:
        prof[f"top_{c}"] = d.groupby("cluster")[c].agg(lambda s: s.value_counts().index[0])
        prof[f"top_{c}_%"] = d.groupby("cluster")[c].agg(lambda s: 100 * s.value_counts(normalize=True).iloc[0])
    # POST-HOC ONLY: the outcome was never used to build or select the clusters
    prof["posthoc_cancel_rate_%"] = 100 * outcome.groupby(labels).mean()
    return prof.round(2)


# ----------------------------------------------------------------------------------------
def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.normpath(os.path.join(script_dir, "..", "outputs"))
    art_dir = os.path.normpath(os.path.join(script_dir, "..", "artifacts"))
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(art_dir, exist_ok=True)

    raw = load_data()
    feat, outcome = clean_and_engineer(raw)

    pre = build_preprocessor()
    X = pre.fit_transform(feat)          # unsupervised: fitting on all rows is not leakage
    print(f"\nClustering matrix: {X.shape[0]:,} rows x {X.shape[1]} columns "
          f"({len(NUMERIC_SCALED)} scaled numeric + one-hot categoricals + {len(BINARY + CYCLIC)} binary/cyclic)")

    # 1) Baseline: untuned K-Means (scikit-learn defaults, k=8)
    base = KMeans(n_clusters=BASELINE_K, random_state=RANDOM_STATE)
    base_labels = base.fit_predict(X)
    base_m = evaluate(X, base_labels)
    print(f"\n=== Baseline K-Means (default settings, k={BASELINE_K}) ===")
    print({k: round(v, 4) for k, v in base_m.items()})

    # 2) Investigate the number of clusters
    print("\n=== K sweep (k-means++, n_init=10) ===")
    sweep = k_sweep(X)
    sweep.to_csv(os.path.join(out_dir, "kmeans_k_sweep.csv"), index=False)
    plot_k_selection(sweep, os.path.join(out_dir, "kmeans_k_selection.png"))

    best_k = int(sweep.loc[sweep["silhouette"].idxmax(), "k"])
    print(f"\nSelected k by silhouette: {best_k}  "
          f"(best Davies-Bouldin at k={int(sweep.loc[sweep['davies_bouldin'].idxmin(), 'k'])})")

    # 3) Final K-Means for this milestone
    km = KMeans(n_clusters=best_k, init="k-means++", n_init=20, random_state=RANDOM_STATE)
    labels = km.fit_predict(X)
    final_m = evaluate(X, labels)
    print(f"\n=== K-Means k={best_k} ===")
    print({k: round(v, 4) for k, v in final_m.items()})

    comparison = pd.DataFrame([
        {"config": f"baseline (k={BASELINE_K}, defaults)", **base_m},
        {"config": f"k-sweep best (k={best_k}, n_init=20)", **final_m},
    ])
    comparison.to_csv(os.path.join(out_dir, "kmeans_baseline_vs_best.csv"), index=False)
    print("\n", comparison.round(4).to_string(index=False))

    # 4) Interpretation
    prof = profile_clusters(feat, labels, outcome)
    prof.to_csv(os.path.join(out_dir, "kmeans_cluster_profiles.csv"))
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 50)
    print("\n=== Cluster profiles (original units) ===")
    print(prof.T.to_string())

    plot_pca(X, labels, f"K-Means (k={best_k}) - PCA projection", os.path.join(out_dir, "kmeans_clusters_pca.png"))

    # 5) Save artifacts (needed later for inference; excluded from the submission ZIP)
    joblib.dump({"preprocessor": pre, "kmeans": km}, os.path.join(art_dir, "kmeans_pipeline.joblib"))
    print(f"\nOutputs saved to {out_dir}\nArtifacts saved to {art_dir}")


if __name__ == "__main__":
    main()
