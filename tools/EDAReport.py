import os
import numpy as np
import pandas as pd
import csv
import matplotlib.pyplot as plt

script_dir = os.path.dirname(os.path.abspath(__file__))

parent_dir = os.path.dirname(script_dir)

file_path = os.path.join(parent_dir, 'data/H2.csv')

dataset = pd.read_csv(file_path)

print(dataset['ADR'].describe())

num_of_entries = len(dataset)

num_of_dup_entries = dataset.duplicated(keep='first').sum()

#dataset = dataset.drop_duplicates(keep='first').reset_index(drop=True)

remaining_entries = len(dataset)

print(f"NUM: {num_of_entries}\nNUM OF DUPES: {num_of_dup_entries}\nREMAINING: {remaining_entries}\n PERCENTAGE OF DUPES: {num_of_dup_entries/num_of_entries * 100}%")

ADR = dataset['ADR'].dropna()

lower_bound = ADR.quantile(0.1)
upper_bound = ADR.quantile(0.99)

ADR_clean = ADR[(ADR >= lower_bound) & (ADR <= upper_bound)]

fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

ax1.boxplot(ADR, patch_artist=True,
            boxprops=dict(facecolor='lightblue', color='blue'),
            medianprops=dict(color='red', linewidth=2))
ax1.set_title('Box Plot', fontsize=12)
ax1.set_ylabel('Values')
ax1.set_xticklabels(['Data Distribution'])
ax1.grid(axis='y', linestyle='--', alpha=0.7)

ax2.hist(ADR, bins=20, color='skyblue', edgecolor='black', alpha=0.8)
ax2.set_title('Histogram Distribution', fontsize=12)
ax2.set_xlabel('Values')
ax2.set_ylabel('Frequency')
ax2.grid(axis='y', linestyle='--', alpha=0.7)

ax3.boxplot(ADR_clean, patch_artist=True,
            boxprops=dict(facecolor='lightblue', color='blue'),
            medianprops=dict(color='red', linewidth=2))
ax3.set_title('Box Plot (Outliers Filtered)', fontsize=12)
ax3.set_ylabel('Values')
ax3.set_xticklabels(['Data Distribution'])
ax3.grid(axis='y', linestyle='--', alpha=0.7)

ax4.hist(ADR_clean, bins=20, color='skyblue', edgecolor='black', alpha=0.8)
ax4.set_title('Histogram Distribution (Outliers Filtered)', fontsize=12)
ax4.set_xlabel('Values')
ax4.set_ylabel('Frequency')
ax4.grid(axis='y', linestyle='--', alpha=0.7)

plt.suptitle('Exploratory Data Analysis: ADR Overview', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.show()



