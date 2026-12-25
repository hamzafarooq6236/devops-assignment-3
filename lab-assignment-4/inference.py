"""Run CI/CD build failure prediction inference.

Reads the test data from /input/data/cicd_build_test_data.csv inside the
container and saves predictions to /output/predictions.csv.
The target column build_status, if present in the input, is excluded from
the input features. build_id is kept only as a row identifier.
"""
import argparse
import os
from pathlib import Path

import joblib
import pandas as pd

FEATURES = [
    "changed_files",
    "build_duration",
    "previous_test_failures",
    "dependency_changes",
    "previous_build_errors",
]
LABEL_MAP = {0: "success", 1: "failure"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Predict CI/CD build outcomes")
    parser.add_argument(
        "--input",
        default=os.environ.get("INPUT_PATH", "/input/data/cicd_build_test_data.csv"),
        help="Input CSV path (default: /input/data/cicd_build_test_data.csv)",
    )
    parser.add_argument(
        "--output",
        default=os.environ.get("OUTPUT_PATH", "/output/predictions.csv"),
        help="Output CSV path (default: /output/predictions.csv)",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("MODEL_PATH", "/app/model.pkl"),
        help="Trained model path (default: /app/model.pkl)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    if not input_path.exists():
        raise FileNotFoundError(f"Input test data not found: {input_path}")

    df = pd.read_csv(input_path)
    missing = [c for c in FEATURES if c not in df.columns]
    if missing:
        raise ValueError(f"Input data is missing required feature columns: {missing}")

    # Exclude build_id (identifier) and build_status (target) from features.
    X = df[FEATURES]

    model = joblib.load(args.model)
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)
    classes = list(model.classes_)
    failure_index = classes.index(1) if 1 in classes else None

    result = pd.DataFrame(
        {
            "build_id": df["build_id"] if "build_id" in df.columns else range(1, len(df) + 1),
            "predicted_build_status": predictions.astype(int),
            "predicted_label": [LABEL_MAP[int(p)] for p in predictions],
            "failure_probability": (
                probabilities[:, failure_index].round(4)
                if failure_index is not None
                else [None] * len(df)
            ),
        }
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False)

    counts = result["predicted_label"].value_counts().to_dict()
    print(f"Read {len(df)} builds from {input_path}")
    print(f"Prediction counts: {counts}")
    print(f"Saved {len(result)} predictions to {output_path}")
    print(result.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
