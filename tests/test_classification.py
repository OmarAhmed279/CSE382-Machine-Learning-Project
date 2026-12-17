"""Run with python -m unittest discover -s tests after reproducing Task B."""
import json
import unittest
import joblib
import numpy as np
import pandas as pd
from src.classification import classification as c
from src.classification.reporting import selected
from src.features.features import FUTURE_OR_OUTCOME_COLUMNS, ID_COLUMNS


class ClassificationChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s, cls.features = c.load_classification_splits()
        cls.row = pd.read_csv(c.PROJECT_ROOT/"sample_booking.csv")

    def test_split_integrity(self):
        s = self.s
        forbidden = FUTURE_OR_OUTCOME_COLUMNS + ID_COLUMNS + [
            "DepositType","RequiredCarParkingSpaces","TotalOfSpecialRequests","ADR"]
        self.assertFalse(set(self.features).intersection(forbidden))
        groups = [set(c.signatures(x)) for x in [s.X_train,s.X_val,s.X_test]]
        self.assertEqual(sum(map(len,groups)), len(set.union(*groups)))
        g = c.signatures(s.X_train)
        for tr, va in c.folds(s):
            self.assertFalse(set(g.iloc[tr]).intersection(g.iloc[va]))
            self.assertEqual(s.y_train.iloc[va].nunique(),2)
        self.assertEqual(len(c.folds(s)),5)

    def test_search_and_selection(self):
        for name in c.available_models():
            df = pd.read_csv(c.OUT/f"{name}_search.csv")
            scores = df[[f"split{i}_test_score" for i in range(5)]]
            self.assertEqual(scores.shape,(20,5))
            self.assertTrue(np.isfinite(scores).all().all())
            params = json.loads((c.OUT/name/"tuned_tune_metrics.json").read_text())
            self.assertAlmostEqual(scores.mean(axis=1).max(),params["best_cv_f1"])
        table = pd.read_csv(c.OUT/"model_comparison.csv")
        self.assertEqual(len(table),6)
        self.assertAlmostEqual(table.f1.max(),selected()["validation_f1"])

    def test_artifacts(self):
        for name in c.available_models():
            for variant in ["baseline","tuned","original","pca","lda"]:
                with self.subTest(name=name,variant=variant):
                    model = joblib.load(c.get_artifact_path(name,variant))
                    self.assertEqual(list(model.feature_names_in_),self.features)
                    scaler=model["preprocessor"].named_transformers_["numeric"]["scaler"]
                    self.assertEqual(scaler.n_samples_seen_,len(self.s.X_train))
                    if variant=="pca":
                        self.assertGreaterEqual(model["reducer"].explained_variance_ratio_.sum(),.95)
                    if variant=="lda":
                        self.assertEqual(model["reducer"].n_components,1)
                    result=c.predict_classification(self.row,name,variant)
                    np.testing.assert_allclose(result.CancellationProbability,
                        model.predict_proba(self.row[self.features])[:,1])
                    self.assertTrue(result.CancellationProbability.between(0,1).all())

    def test_schema_and_unknown_categories(self):
        m = selected()
        def predict(row):
            return c.predict_classification(row,m["model"],m["variant"])
        with self.assertRaisesRegex(ValueError,"LeadTime"):
            predict(self.row.drop(columns="LeadTime"))
        with self.assertRaisesRegex(ValueError,"positive guest"):
            predict(self.row.assign(Adults=0))
        pd.testing.assert_frame_equal(predict(self.row),predict(self.row.assign(
            Meal="  BB ",ReservationStatus="Canceled",IsCanceled=1,ADR=999)))
        self.assertTrue(predict(self.row.assign(Country="NEW",Children=np.nan))
                        .CancellationProbability.between(0,1).all())
