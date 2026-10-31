import os
import pandas as pd

def get_dataset():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.dirname(script_dir)
    project_dir = os.path.dirname(src_dir)
    file_path = os.path.join(project_dir, 'data/H2.csv')

    dataset = pd.read_csv(file_path)
    return dataset