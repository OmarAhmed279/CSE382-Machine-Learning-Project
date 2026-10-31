import src.data.loader as loader
import src.data.splitter as splitter
import src.preprocessing.preprocessor as preprocessor
import src.features.features as feature_handler

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

dataset = loader.get_dataset()
dataset = preprocessor.preprocess(dataset)
dataset = preprocessor.clean_adr(dataset)

X, y, numeric_features, categorical_features = feature_handler.get_features(dataset) #get the features (actual data) and the target features (their names) for the pipeline

X_train, X_val, X_test, y_train, y_val, y_test = splitter.split_data(X, y, test_size=0.2, random_state=42) #split the data

print(f"Training set rows:   {X_train.shape[0]}")
print(f"Validation set rows: {X_val.shape[0]}")
print(f"Final Test set rows: {X_test.shape[0]} (Locked until Milestone 2)")

numeric_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="constant", fill_value=0)),
        ("scaler", StandardScaler()),
    ]
)

categorical_transformer = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="constant", fill_value="missing")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numeric_features),
        ("cat", categorical_transformer, categorical_features),
    ]
)

baseline_pipeline = Pipeline(
    steps=[("preprocessor", preprocessor), ("regressor", LinearRegression())]
)

baseline_pipeline.fit(X_train, y_train)

y_pred = baseline_pipeline.predict(X_val)

mae = mean_absolute_error(y_val, y_pred)
rmse = np.sqrt(mean_squared_error(y_val, y_pred))
r2 = r2_score(y_val, y_pred)

print(f"Baseline Linear Regression Results:")
print(f"MAE:  {mae:.4f}")
print(f"RMSE: {rmse:.4f}")
print(f"R2:   {r2:.4f}")