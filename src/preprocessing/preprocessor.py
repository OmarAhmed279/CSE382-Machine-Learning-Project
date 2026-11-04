import pandas as pd

def preprocess(dataset: pd.DataFrame):
    dataset = dataset.dropna(how="all").dropna(how="all", axis=1).drop_duplicates(keep='first').reset_index(drop=True)
    return dataset

def clean_adr(dataset: pd.DataFrame):
    # Reviewed improvement: use a fixed domain rule so validation/test targets do
    # not influence a percentile calculated before the supervised split.
    mask = (dataset['ADR'] > 0) & (dataset['ADR'] <= 1000)
    return dataset[mask].copy()
