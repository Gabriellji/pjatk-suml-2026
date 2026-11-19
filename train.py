"""Train the cost-sensitive credit-risk model and save it to models/credit_model.joblib."""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.metrics import confusion_matrix, make_scorer, roc_auc_score
from sklearn.model_selection import (
    GridSearchCV,
    TunedThresholdClassifierCV,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from credit_schema import COLUMNS, FEATURES, NUMERIC, TARGET, total_cost

DATA_PATH = Path("data/german.data")
MODEL_PATH = Path("models/credit_model.joblib")
METRICS_PATH = Path("models/metrics.json")
SEED = 42


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, sep=" ", header=None, names=[*COLUMNS, TARGET])
    df[TARGET] = (df[TARGET] == 2).astype(int)
    return df


def build_search(features: list[str]) -> GridSearchCV:
    categorical = [c for c in features if c not in NUMERIC]
    numeric = [c for c in features if c in NUMERIC]
    preprocess = ColumnTransformer(
        [
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                categorical,
            ),
            ("num", "passthrough", numeric),
        ]
    ).set_output(transform="pandas")
    pipeline = Pipeline(
        [
            ("preprocess", preprocess),
            ("model", LGBMClassifier(random_state=SEED, verbosity=-1)),
        ]
    )
    grid = {
        "model__n_estimators": [100, 300],
        "model__learning_rate": [0.03, 0.1],
        "model__num_leaves": [7, 15],
        "model__min_child_samples": [10, 30],
    }
    return GridSearchCV(pipeline, grid, scoring="roc_auc", cv=5, n_jobs=-1)


def fit_cost_tuned(
    features: list[str], x_train: pd.DataFrame, y_train: pd.Series
) -> TunedThresholdClassifierCV:
    search = build_search(features).fit(x_train[features], y_train)
    cost_scorer = make_scorer(total_cost, greater_is_better=False)
    tuned = TunedThresholdClassifierCV(
        search.best_estimator_, scoring=cost_scorer, cv=5, random_state=SEED
    )
    return tuned.fit(x_train[features], y_train)


def evaluate(
    model: TunedThresholdClassifierCV,
    features: list[str],
    x_test: pd.DataFrame,
    y_test: pd.Series,
) -> dict[str, float]:
    y_pred = model.predict(x_test[features])
    proba = model.predict_proba(x_test[features])[:, 1]
    tn, fp, fn, tp = confusion_matrix(y_test, y_pred, labels=[0, 1]).ravel()
    return {
        "threshold": round(float(model.best_threshold_), 3),
        "cost_per_applicant": round(total_cost(y_test, y_pred) / len(y_test), 3),
        "roc_auc": round(float(roc_auc_score(y_test, proba)), 3),
        "bad_caught_recall": round(tp / (tp + fn), 3),
        "good_rejected_rate": round(fp / (fp + tn), 3),
    }


def main() -> None:
    df = load_data()
    x_train, x_test, y_train, y_test = train_test_split(
        df[COLUMNS], df[TARGET], test_size=0.2, stratify=df[TARGET], random_state=SEED
    )
    n_test = len(y_test)
    baselines = {
        "approve_everyone": round(total_cost(y_test, np.zeros(n_test)) / n_test, 3),
        "reject_everyone": round(total_cost(y_test, np.ones(n_test)) / n_test, 3),
    }

    model = fit_cost_tuned(FEATURES, x_train, y_train)
    with_protected = fit_cost_tuned(COLUMNS, x_train, y_train)
    metrics = {
        "model_18_features": evaluate(model, FEATURES, x_test, y_test),
        "comparison_20_features_incl_protected": evaluate(
            with_protected, COLUMNS, x_test, y_test
        ),
        "baselines_cost_per_applicant": baselines,
        "test_rows": n_test,
        "test_bad_share": round(float(y_test.mean()), 3),
    }

    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
