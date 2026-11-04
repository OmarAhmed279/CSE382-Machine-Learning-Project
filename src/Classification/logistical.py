# logistical.py
import datetime
import os
import sys
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

# Ensure Python can resolve custom modules depending on where you place this file
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import your preprocessing pipeline function
from Preprocessing.preprocessing import run_preprocessing


def main():
  # 1. Path to your dataset
  file_path = r"C:\Users\DELL\CSE382-Machine-Learning-Project\data\H2.csv"

  # 2. Execute preprocessing (Loading, Cleaning, Splitting, Encoding, Scaling)
  X_train, X_test, y_train, y_test = run_preprocessing(file_path)

  # 3. Initialize and train the Logistic Regression baseline
  print("\nTraining Logistic Regression model...")
  model = LogisticRegression(max_iter=1000, random_state=42)
  model.fit(X_train, y_train)

  # 4. Generate predictions on the test set
  y_pred = model.predict(X_test)

  # 5. Build the output text content
  separator = "=" * 40
  output_lines = [
      separator,
      "  LOGISTIC REGRESSION BASELINE METRICS",
      separator,
      f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}",
      f"Precision: {precision_score(y_test, y_pred):.4f}",
      f"Recall:    {recall_score(y_test, y_pred):.4f}",
      f"F1-Score:  {f1_score(y_test, y_pred):.4f}",
      "\nConfusion Matrix:",
      str(confusion_matrix(y_test, y_pred)),
      "\nClassification Report:",
      classification_report(y_test, y_pred),
  ]

  report_text = "\n".join(output_lines)

  # 6. Print to console
  print("\n" + report_text)

  # 7. Save output to the Outputs directory with a timestamped filename
  project_root = os.path.abspath(
      os.path.join(os.path.dirname(__file__), "../../")
  )
  output_dir = os.path.join(project_root, "Outputs")
  os.makedirs(output_dir, exist_ok=True)

  timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
  filename = f"logistic_regression_metrics_{timestamp}.txt"
  output_file_path = os.path.join(output_dir, filename)

  with open(output_file_path, "w", encoding="utf-8") as f:
    f.write(report_text)

  print(f"\n[INFO] Metrics successfully saved to: {output_file_path}")


if __name__ == "__main__":
  main()