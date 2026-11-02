import os
import pandas as pd
import numpy as np

from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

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

def audit_and_explore_data(df):
    """Performs foundational EDA: prints dimensions, data types count, and missing values."""
    print("\n================ STEP 1: EDA & DATA AUDIT ================")
    print(f"Total rows: {df.shape[0]:,}")
    print(f"Total columns: {df.shape[1]}")
    
    print("\nData Types breakdown:")
    print(df.dtypes.value_counts())
    
    print("\nMissing values per column in raw data (showing columns with >0 nulls):")
    missing = df.isnull().sum()
    missing_filtered = missing[missing > 0]
    if not missing_filtered.empty:
        print(missing_filtered)
    else:
        print("No missing values found in the raw dataset.")

def clean_invalid_data(df):
    """
    Identifies and removes invalid rows based on logical business rules:
    1. Zero total guests (Adults + Children + Babies == 0)
    2. Negative LeadTime
    3. Negative ADR
    """
    print("\n================ STEP 2: INVALID DATA CLEANING ================")
    initial_shape = df.shape[0]
    
    total_guests = df['Adults'] + df['Children'] + df['Babies']
    zero_guests_mask = (total_guests == 0)
    neg_lead_mask = (df['LeadTime'] < 0)
    neg_adr_mask = (df['ADR'] < 0)
    
    print(f"-> Bookings with 0 total guests: {zero_guests_mask.sum():,}")
    print(f"-> Bookings with negative LeadTime: {neg_lead_mask.sum():,}")
    print(f"-> Bookings with negative ADR: {neg_adr_mask.sum():,}")
    
    invalid_mask = zero_guests_mask | neg_lead_mask | neg_adr_mask
    df_cleaned = df[~invalid_mask].copy()
    
    total_dropped = initial_shape - df_cleaned.shape[0]
    print(f"-> Total invalid rows removed: {total_dropped:,}")
    print(f"-> Shape after invalid data cleaning: {df_cleaned.shape}")
    
    return df_cleaned

def check_and_remove_duplicates(df):
    """
    Checks for exact duplicate rows, reports the count, 
    and drops them to prevent artificial density bias in clustering.
    """
    print("\n================ STEP 3: DUPLICATE AUDIT ================")
    initial_count = df.shape[0]
    
    duplicates_count = df.duplicated().sum()
    pct_duplicates = (duplicates_count / initial_count) * 100
    print(f"-> Exact duplicate rows found: {duplicates_count:,} ({pct_duplicates:.2f}%)")
    
    if duplicates_count > 0:
        df = df.drop_duplicates().copy()
        print(f"-> Duplicates removed. New dataset shape: {df.shape}")
    else:
        print("-> No duplicate rows found. Shape remains unchanged.")
        
    return df

def preprocess_country_column(df, top_n=10):
    """Groups rare countries into 'Other' to handle high cardinality."""
    print(f"\n================ STEP 4: COUNTRY CARDINALITY REDUCTION (Top {top_n}) ================")
    df = df.copy()
    if 'Country' in df.columns:
        unique_countries_before = df['Country'].nunique()
        top_countries = df['Country'].value_counts().nlargest(top_n).index
        
        df['Country'] = df['Country'].where(df['Country'].isin(top_countries), other='Other')
        unique_countries_after = df['Country'].nunique()
        
        print(f"-> Unique countries before reduction: {unique_countries_before}")
        print(f"-> Unique countries retained (+ 'Other' category): {unique_countries_after}")
    return df

def generate_summary_stats(df):
    """Computes and prints comprehensive summary statistics for numerical clustering features."""
    print("\n================ STEP 5: SUMMARY STATISTICS ================")
    num_cols = [
        'LeadTime', 'StaysInWeekendNights', 'StaysInWeekNights', 
        'Adults', 'ADR', 'TotalOfSpecialRequests', 'BookingChanges'
    ]
    
    stats = df[num_cols].describe(percentiles=[0.25, 0.5, 0.75, 0.95, 0.99]).T
    stats['median'] = df[num_cols].median()
    stats['skewness'] = df[num_cols].skew()
    
    cols_order = ['count', 'mean', 'std', 'min', '50%', 'max', 'median', 'skewness', '95%', '99%']
    stats = stats[cols_order]
    
    print(stats.to_string())
    return stats

def get_clustering_feature_groups():
    """
    Defines feature groups categorized by their specific imputation strategy:
    1. Zero Imputation (counts/preferences where blank = 0)
    2. Median Imputation (continuous/skewed variables like LeadTime, ADR)
    3. Mode Imputation (categorical variables like Country, CustomerType, Meal, etc.)
    """
    zero_impute_numeric = [
        'Children', 'Babies', 'RequiredCarParkingSpaces', 
        'TotalOfSpecialRequests', 'BookingChanges', 'DaysInWaitingList'
    ]
    
    median_impute_numeric = [
        'LeadTime', 'StaysInWeekendNights', 'StaysInWeekNights', 
        'Adults', 'ADR'
    ]
    
    categorical_features = [
        'Country', 'ArrivalDateMonth', 'Meal', 'MarketSegment', 
        'DistributionChannel', 'ReservedRoomType', 'AssignedRoomType', 
        'DepositType', 'CustomerType', 'IsRepeatedGuest'
    ]
    
    return zero_impute_numeric, median_impute_numeric, categorical_features

def build_clustering_preprocessor():
    """Builds a scikit-learn ColumnTransformer with tailored pipelines for each feature group."""
    zero_num, median_num, cat_feats = get_clustering_feature_groups()
    
    # 1. Pipeline for zero-imputed numerical features (Impute 0 -> Scale)
    zero_numeric_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='constant', fill_value=0)),
        ('scaler', StandardScaler())
    ])
    
    # 2. Pipeline for continuous numerical features (Impute Median -> Scale)
    median_numeric_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='median')),
        ('scaler', StandardScaler())
    ])
    
    # 3. Pipeline for categorical features (Impute Mode -> One-Hot Encode)
    categorical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
    ])
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('zero_num', zero_numeric_transformer, zero_num),
            ('median_num', median_numeric_transformer, median_num),
            ('cat', categorical_transformer, cat_feats)
        ]
    )
    
    return preprocessor

if __name__ == "__main__":
    # 1. Load Data & Audit
    df_raw = load_data()
    audit_and_explore_data(df_raw)
    
    # 2. Clean Invalid Data & Duplicates
    df_clean = clean_invalid_data(df_raw)
    df_dedup = check_and_remove_duplicates(df_clean)
    
    # 3. Preprocess Country Cardinality
    df_final = preprocess_country_column(df_dedup, top_n=10)
    
    # 4. Generate Summary Statistics
    generate_summary_stats(df_final)
    
    # 5. Build and Test Preprocessing Pipeline Transformation
    print("\n================ STEP 6: FEATURE MATRIX TRANSFORMATION ================")
    zero_num, median_num, cat_feats = get_clustering_feature_groups()
    selected_features = zero_num + median_num + cat_feats
    
    X = df_final[selected_features]
    print(f"-> Selected feature count: {len(selected_features)}")
    print(f"-> Matrix subset shape before transformation: {X.shape}")
    
    preprocessor = build_clustering_preprocessor()
    X_processed = preprocessor.fit_transform(X)
    
    print(f"\nPreprocessing pipeline executed successfully!")
    print(f"Final feature matrix shape for clustering: {X_processed.shape}")