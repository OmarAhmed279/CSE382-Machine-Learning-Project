# logistical.py
import sys
import os
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# Ensure Python can resolve custom modules depending on where you place this file
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import your preprocessing pipeline function
from Preprocessing.preprocessing import run_preprocessing


def main():
    # 1. Path to your dataset
    file_path = r'C:\Users\DELL\CSE382-Machine-Learning-Project\data\H2.csv'

    # 2. Execute preprocessing (Loading, Cleaning, Splitting, Encoding, Scaling)
    X_train, X_test, y_train, y_test = run_preprocessing(file_path)

    # 3. Initialize and train the Logistic Regression baseline
    print("\nTraining Logistic Regression model...")
    model = LogisticRegression(max_iter=1000, random_state=42)
    model.fit(X_train, y_train)

    # 4. Generate predictions on the test set
    y_pred = model.predict(X_test)

    # 5. Output performance metrics
    print("\n" + "=" * 40)
    print("  LOGISTIC REGRESSION BASELINE METRICS")
    print("=" * 40)
    print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(f"Precision: {precision_score(y_test, y_pred):.4f}")
    print(f"Recall:    {recall_score(y_test, y_pred):.4f}")
    print(f"F1-Score:  {f1_score(y_test, y_pred):.4f}")

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))


if __name__ == '__main__':
    main()