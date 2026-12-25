"""Train a Random Forest model to predict CI/CD build success/failure.

Features: changed_files, build_duration, previous_test_failures,
dependency_changes, previous_build_errors.
Target: build_status (1 = failure, 0 = success, inferred from the dataset
pattern where class 1 has higher failures/errors/duration).
build_id is an identifier and is excluded from the features.
"""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score,
                             recall_score)
from sklearn.model_selection import cross_val_score, train_test_split

FEATURES = [
    "changed_files",
    "build_duration",
    "previous_test_failures",
    "dependency_changes",
    "previous_build_errors",
]
TARGET = "build_status"
BASE = Path(__file__).resolve().parent
DATA = BASE / "cicd_build_training_dataset.csv"


def make_model() -> RandomForestClassifier:
    return RandomForestClassifier(
        n_estimators=300,
        max_depth=None,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )


def main() -> None:
    df = pd.read_csv(DATA)
    X = df[FEATURES]
    y = df[TARGET]

    # Honest hold-out evaluation before final training on all data.
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    eval_model = make_model()
    eval_model.fit(X_train, y_train)
    y_pred = eval_model.predict(X_test)

    cv_scores = cross_val_score(make_model(), X, y, cv=5, scoring="accuracy")

    metrics = {
        "dataset_rows": int(len(df)),
        "features": FEATURES,
        "target": TARGET,
        "target_mapping": {"0": "success", "1": "failure"},
        "class_counts": {str(k): int(v) for k, v in y.value_counts().sort_index().items()},
        "holdout_test_size": int(len(y_test)),
        "holdout_accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "holdout_precision_failure": round(float(precision_score(y_test, y_pred, pos_label=1)), 4),
        "holdout_recall_failure": round(float(recall_score(y_test, y_pred, pos_label=1)), 4),
        "holdout_f1_failure": round(float(f1_score(y_test, y_pred, pos_label=1)), 4),
        "confusion_matrix_labels_0_success_1_failure": confusion_matrix(y_test, y_pred).tolist(),
        "classification_report": classification_report(
            y_test, y_pred, target_names=["success", "failure"], output_dict=True
        ),
        "cross_validation_accuracy_mean": round(float(cv_scores.mean()), 4),
        "cross_validation_accuracy_std": round(float(cv_scores.std()), 4),
        "cross_validation_scores": [round(float(s), 4) for s in cv_scores],
    }

    # Final model trained on the full training dataset.
    final_model = make_model()
    final_model.fit(X, y)
    metrics["feature_importances"] = {
        feature: round(float(importance), 4)
        for feature, importance in zip(FEATURES, final_model.feature_importances_)
    }

    joblib.dump(final_model, BASE / "model.pkl")
    (BASE / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))
    print(f"Saved model to {BASE / 'model.pkl'}")


if __name__ == "__main__":
    main()
