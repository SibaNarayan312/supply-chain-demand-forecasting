import sys
from pathlib import Path
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data_cleaning import load_raw_data, validate_data, clean_data
from src.feature_engineering import build_features, FEATURE_COLUMNS, chronological_split
from src.evaluation import forecast_metrics
from src.inventory import inventory_metrics
from src.pipeline import run_pipeline


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = load_raw_data(ROOT / "data/raw/daily_demand.csv")
        cls.clean, _ = clean_data(cls.raw)

    def test_loading_and_validation(self):
        finding = validate_data(self.raw)
        self.assertEqual(finding["duplicate_dates"], 0)
        self.assertGreater(len(self.raw), 0)

    def test_cleaning_orders_data_and_preserves_rows(self):
        self.assertTrue(self.clean["order_date"].is_monotonic_increasing)
        self.assertEqual(len(self.clean), len(self.raw))

    def test_features_are_historical(self):
        featured = build_features(self.clean)
        self.assertFalse(featured[FEATURE_COLUMNS].isna().any().any())
        first = featured.iloc[0]
        source_index = self.clean.index[self.clean["order_date"] == first["order_date"]][0]
        self.assertEqual(first["lag_1"], self.clean.loc[source_index - 1, "demand"])
        self.assertNotIn("demand", FEATURE_COLUMNS)

    def test_chronological_split(self):
        train, validation, test = chronological_split(build_features(self.clean))
        self.assertLess(train["order_date"].max(), validation["order_date"].min())
        self.assertLess(validation["order_date"].max(), test["order_date"].min())

    def test_metrics_and_inventory(self):
        metrics = forecast_metrics([100, 120], [110, 100])
        self.assertEqual(metrics["MAE"], 15.0)
        inventory = inventory_metrics(pd.DataFrame({"actual": [100, 120], "prediction": [110, 100]}))
        self.assertGreater(inventory.loc[0, "reorder_point"], 0)

    def test_pipeline_outputs(self):
        result = run_pipeline(ROOT)
        self.assertFalse(result["results"].empty)
        self.assertTrue((ROOT / "reports/model_results.csv").exists())
        self.assertTrue((ROOT / "dashboard/dashboard_data.csv").exists())


if __name__ == "__main__":
    unittest.main()
