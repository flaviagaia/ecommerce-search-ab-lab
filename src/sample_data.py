from __future__ import annotations

import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd


PRODUCTS = [
    ("SKU-1001", "Sony Noise Cancelling Headphones", "Wireless over-ear headphones with active noise cancellation.", "audio", 349.0, 0.95, 0.86, 0.84),
    ("SKU-1002", "Bose Quiet Wireless Headphones", "Premium bluetooth headphones with immersive sound.", "audio", 329.0, 0.81, 0.67, 0.68),
    ("SKU-1003", "Logitech MX Keys Keyboard", "Wireless keyboard for office productivity and multi-device pairing.", "computer_accessories", 119.0, 0.88, 0.69, 0.84),
    ("SKU-1004", "Razer Gaming Mechanical Keyboard", "RGB mechanical keyboard with tactile switches for gaming.", "computer_accessories", 169.0, 0.84, 0.71, 0.79),
    ("SKU-1005", "Apple Watch SE", "Smartwatch with fitness tracking and notifications.", "wearables", 249.0, 0.95, 0.83, 0.67),
    ("SKU-1006", "Garmin Forerunner 255", "Running watch with GPS and advanced workout metrics.", "wearables", 299.0, 0.86, 0.7, 0.81),
    ("SKU-1007", "Dyson Cordless Vacuum", "Cordless vacuum cleaner with strong suction.", "home_appliances", 399.0, 0.83, 0.82, 0.59),
    ("SKU-1008", "Shark Cordless Vacuum", "Cordless vacuum with auto-empty docking station.", "home_appliances", 379.0, 0.81, 0.67, 0.75),
]

SEARCH_CASES = [
    ("Q-1001", "wireless headphones", "SKU-1001"),
    ("Q-1002", "office keyboard", "SKU-1003"),
    ("Q-1003", "running watch", "SKU-1006"),
    ("Q-1004", "cordless vacuum", "SKU-1007"),
]

AB_TEST_CONFIG = {
    "experiment_name": "ecommerce_search_ranking_ab_lab",
    "variants": [
        {"id": "A", "name": "lexical_baseline", "description": "TF-IDF lexical ranking only."},
        {"id": "B", "name": "lexical_plus_business", "description": "Lexical ranking plus popularity, margin, and inventory signals."},
    ],
    "metrics": ["hit_rate_at_1", "mrr"],
}


def _atomic_write_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", suffix=".csv", delete=False, dir=path.parent, encoding="utf-8") as tmp_file:
        temp_path = Path(tmp_file.name)
    try:
        df.to_csv(temp_path, index=False)
        temp_path.replace(path)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def _atomic_write_json(payload: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", suffix=".json", delete=False, dir=path.parent, encoding="utf-8") as tmp_file:
        temp_path = Path(tmp_file.name)
    try:
        temp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        temp_path.replace(path)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def ensure_dataset(base_dir: str | Path) -> dict[str, str]:
    base_path = Path(base_dir)
    products_path = base_path / "data" / "raw" / "search_products.csv"
    cases_path = base_path / "data" / "raw" / "search_cases.csv"
    config_path = base_path / "experiments" / "ab_test_config.json"

    products_df = pd.DataFrame(
        PRODUCTS,
        columns=[
            "sku",
            "title",
            "description",
            "category",
            "price",
            "popularity_score",
            "margin_score",
            "inventory_score",
        ],
    )
    cases_df = pd.DataFrame(
        SEARCH_CASES,
        columns=["query_id", "query_text", "expected_sku"],
    )

    _atomic_write_csv(products_df, products_path)
    _atomic_write_csv(cases_df, cases_path)
    _atomic_write_json(AB_TEST_CONFIG, config_path)

    return {
        "products_path": str(products_path),
        "cases_path": str(cases_path),
        "config_path": str(config_path),
    }
