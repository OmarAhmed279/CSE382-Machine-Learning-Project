import os
import pandas as pd
import numpy as np

try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    PLOTTING_AVAILABLE = True
except ImportError:
    PLOTTING_AVAILABLE = False

from preprocess import load_data, clean_invalid_data, check_and_remove_duplicates

def generate_advanced_eda_plots(df):
    """Generates advanced exploratory data analysis plots for hotel booking clustering."""
    if not PLOTTING_AVAILABLE:
        print("-> Plotting skipped: seaborn and matplotlib are not installed.")
        return

    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "..", "outputs")
    os.makedirs(output_dir, exist_ok=True)
    
    sns.set_theme(style="whitegrid")
    print("\n================ GENERATING ADVANCED EDA PLOTS ================")

    # 1. Correlation Heatmap of Numerical Features
    plt.figure(figsize=(10, 8))
    num_cols = [
        'LeadTime', 'StaysInWeekendNights', 'StaysInWeekNights', 
        'Adults', 'Children', 'Babies', 'ADR', 
        'RequiredCarParkingSpaces', 'TotalOfSpecialRequests', 'BookingChanges'
    ]
    corr = df[num_cols].corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap='coolwarm', vmin=-1, vmax=1, linewidths=0.5)
    plt.title('Correlation Heatmap of Numerical Features', fontsize=14, fontweight='bold')
    plt.savefig(os.path.join(output_dir, 'correlation_heatmap.png'), dpi=300, bbox_inches='tight')
    plt.close()
    print("-> Saved: correlation_heatmap.png")

    # 2. ADR Distribution by Customer Type (Boxplot)
    plt.figure(figsize=(10, 6))
    # Filter extreme ADR outliers just for clean boxplot visualization
    df_filtered_adr = df[df['ADR'] < 1000] 
    sns.boxplot(data=df_filtered_adr, x='CustomerType', y='ADR', palette='Set2')
    plt.title('Average Daily Rate (ADR) Distribution by Customer Type', fontsize=14, fontweight='bold')
    plt.xlabel('Customer Type')
    plt.ylabel('ADR ($)')
    plt.savefig(os.path.join(output_dir, 'adr_by_customer_type_boxplot.png'), dpi=300, bbox_inches='tight')
    plt.close()
    print("-> Saved: adr_by_customer_type_boxplot.png")

    # 3. Top 10 Countries Bar Chart (Pre-Grouping View)
    plt.figure(figsize=(12, 6))
    top_countries = df['Country'].value_counts().nlargest(10)
    ax = sns.barplot(x=top_countries.index, y=top_countries.values, palette='crest')
    plt.title('Top 10 Source Countries for Bookings', fontsize=14, fontweight='bold')
    plt.xlabel('Country Code')
    plt.ylabel('Booking Count')
    for p in ax.patches:
        ax.annotate(f'{p.get_height():,}', (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom', fontsize=9, xytext=(0, 3), textcoords='offset points')
    plt.savefig(os.path.join(output_dir, 'top_10_countries.png'), dpi=300, bbox_inches='tight')
    plt.close()
    print("-> Saved: top_10_countries.png")

    # 4. Special Requests Count Plot
    plt.figure(figsize=(8, 5))
    ax = sns.countplot(data=df, x='TotalOfSpecialRequests', palette='magma')
    plt.title('Distribution of Total Special Requests per Booking', fontsize=14, fontweight='bold')
    plt.xlabel('Number of Special Requests')
    plt.ylabel('Frequency')
    for p in ax.patches:
        ax.annotate(f'{p.get_height():,}', (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom', fontsize=9, xytext=(0, 3), textcoords='offset points')
    plt.savefig(os.path.join(output_dir, 'special_requests_distribution.png'), dpi=300, bbox_inches='tight')
    plt.close()
    print("-> Saved: special_requests_distribution.png")

    print(f"\nAll advanced EDA plots successfully saved to '{output_dir}'!")

if __name__ == "__main__":
    df_raw = load_data()
    df_clean = clean_invalid_data(df_raw)
    df_dedup = check_and_remove_duplicates(df_clean)
    generate_advanced_eda_plots(df_dedup)