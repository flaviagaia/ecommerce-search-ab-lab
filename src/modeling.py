from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.sample_data import ensure_dataset


def _normalize(values: np.ndarray) -> np.ndarray:
    values = values.astype("float32")
    minimum = float(values.min())
    maximum = float(values.max())
    if maximum - minimum < 1e-8:
        return np.zeros_like(values, dtype="float32")
    return (values - minimum) / (maximum - minimum)


def _mrr(ordered_skus: list[str], expected_sku: str) -> float:
    for rank, sku in enumerate(ordered_skus, start=1):
        if sku == expected_sku:
            return 1.0 / float(rank)
    return 0.0


def _evaluate(df: pd.DataFrame) -> dict:
    hit_rate = float((df["top_sku"] == df["expected_sku"]).mean())
    mrr = float(df["mrr"].mean())
    return {"hit_rate_at_1": round(hit_rate, 4), "mrr": round(mrr, 4)}


def run_pipeline(base_dir: str | Path) -> dict:
    base_path = Path(base_dir)
    dataset = ensure_dataset(base_path)
    products = pd.read_csv(dataset["products_path"])
    cases = pd.read_csv(dataset["cases_path"])

    corpus = (products["title"] + " " + products["description"] + " " + products["category"]).tolist()
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    doc_matrix = vectorizer.fit_transform(corpus)

    variant_a_rows = []
    variant_b_rows = []

    for _, case in cases.iterrows():
        query_vector = vectorizer.transform([case["query_text"]])
        lexical_scores = cosine_similarity(query_vector, doc_matrix).reshape(-1)
        lexical_component = _normalize(lexical_scores)
        popularity_component = _normalize(products["popularity_score"].to_numpy(dtype="float32"))
        margin_component = _normalize(products["margin_score"].to_numpy(dtype="float32"))
        inventory_component = _normalize(products["inventory_score"].to_numpy(dtype="float32"))

        variant_a_scores = lexical_component
        variant_b_scores = (
            0.60 * lexical_component
            + 0.20 * popularity_component
            + 0.10 * margin_component
            + 0.10 * inventory_component
        )

        ranked_a = products.copy()
        ranked_a["score"] = np.round(variant_a_scores, 4)
        ranked_a = ranked_a.sort_values(by="score", ascending=False).reset_index(drop=True)

        ranked_b = products.copy()
        ranked_b["score"] = np.round(variant_b_scores, 4)
        ranked_b = ranked_b.sort_values(by="score", ascending=False).reset_index(drop=True)

        variant_a_rows.append(
            {
                "query_id": case["query_id"],
                "query_text": case["query_text"],
                "expected_sku": case["expected_sku"],
                "top_sku": ranked_a.loc[0, "sku"],
                "mrr": _mrr(ranked_a["sku"].tolist(), case["expected_sku"]),
            }
        )
        variant_b_rows.append(
            {
                "query_id": case["query_id"],
                "query_text": case["query_text"],
                "expected_sku": case["expected_sku"],
                "top_sku": ranked_b.loc[0, "sku"],
                "mrr": _mrr(ranked_b["sku"].tolist(), case["expected_sku"]),
            }
        )

    variant_a_df = pd.DataFrame(variant_a_rows)
    variant_b_df = pd.DataFrame(variant_b_rows)
    metrics_a = _evaluate(variant_a_df)
    metrics_b = _evaluate(variant_b_df)

    best_variant = "B" if (metrics_b["hit_rate_at_1"], metrics_b["mrr"]) > (metrics_a["hit_rate_at_1"], metrics_a["mrr"]) else "A"

    processed_dir = base_path / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)
    variant_a_path = processed_dir / "variant_a_results.csv"
    variant_b_path = processed_dir / "variant_b_results.csv"
    report_path = processed_dir / "ab_search_report.json"

    variant_a_df.to_csv(variant_a_path, index=False)
    variant_b_df.to_csv(variant_b_path, index=False)

    summary = {
        "dataset_source": "ecommerce_search_ab_sample",
        "product_count": int(len(products)),
        "query_count": int(len(cases)),
        "variant_a": metrics_a,
        "variant_b": metrics_b,
        "best_variant": best_variant,
        "improvement_hit_rate": round(metrics_b["hit_rate_at_1"] - metrics_a["hit_rate_at_1"], 4),
        "variant_a_artifact": str(variant_a_path),
        "variant_b_artifact": str(variant_b_path),
        "report_artifact": str(report_path),
        "experiment_config_artifact": dataset["config_path"],
    }
    report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary
