"""Single source of truth for the German credit columns and cost rule, shared by train.py and app.py."""

import numpy as np
from sklearn.metrics import confusion_matrix

COLUMNS: list[str] = [
    "checking_account",
    "duration_months",
    "credit_history",
    "purpose",
    "credit_amount",
    "savings",
    "employment_since",
    "installment_rate_pct",
    "personal_status_sex",
    "other_debtors",
    "residence_since",
    "property",
    "age",
    "other_installment_plans",
    "housing",
    "existing_credits",
    "job",
    "people_liable",
    "telephone",
    "foreign_worker",
]
TARGET = "credit_risk"

PROTECTED: list[str] = ["personal_status_sex", "foreign_worker"]

NUMERIC: list[str] = [
    "duration_months",
    "credit_amount",
    "installment_rate_pct",
    "residence_since",
    "age",
    "existing_credits",
    "people_liable",
]

CATEGORY_LABELS: dict[str, dict[str, str]] = {
    "checking_account": {
        "A11": "< 0 DM",
        "A12": "0 – 200 DM",
        "A13": ">= 200 DM / salary paid in for 1+ year",
        "A14": "No checking account",
    },
    "credit_history": {
        "A30": "No credits taken / all paid back duly",
        "A31": "All credits at this bank paid back duly",
        "A32": "Existing credits paid back duly so far",
        "A33": "Delays in paying off in the past",
        "A34": "Critical account / credits at other banks",
    },
    "purpose": {
        "A40": "Car (new)",
        "A41": "Car (used)",
        "A42": "Furniture / equipment",
        "A43": "Radio / television",
        "A44": "Domestic appliances",
        "A45": "Repairs",
        "A46": "Education",
        "A48": "Retraining",
        "A49": "Business",
        "A410": "Other",
    },
    "savings": {
        "A61": "< 100 DM",
        "A62": "100 – 500 DM",
        "A63": "500 – 1000 DM",
        "A64": ">= 1000 DM",
        "A65": "Unknown / no savings account",
    },
    "employment_since": {
        "A71": "Unemployed",
        "A72": "< 1 year",
        "A73": "1 – 4 years",
        "A74": "4 – 7 years",
        "A75": ">= 7 years",
    },
    "other_debtors": {
        "A101": "None",
        "A102": "Co-applicant",
        "A103": "Guarantor",
    },
    "property": {
        "A121": "Real estate",
        "A122": "Building society savings / life insurance",
        "A123": "Car or other",
        "A124": "Unknown / no property",
    },
    "other_installment_plans": {
        "A141": "Bank",
        "A142": "Stores",
        "A143": "None",
    },
    "housing": {
        "A151": "Rent",
        "A152": "Own",
        "A153": "For free",
    },
    "job": {
        "A171": "Unemployed / unskilled, non-resident",
        "A172": "Unskilled, resident",
        "A173": "Skilled employee / official",
        "A174": "Management / self-employed / highly qualified",
    },
    "telephone": {
        "A191": "None",
        "A192": "Yes, in the applicant's name",
    },
}

FEATURES: list[str] = [c for c in COLUMNS if c not in PROTECTED]
CATEGORICAL: list[str] = [c for c in FEATURES if c not in NUMERIC]

COST_FALSE_APPROVAL = 5
COST_FALSE_REJECTION = 1


def total_cost(y_true: np.ndarray, y_pred: np.ndarray) -> int:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return int(COST_FALSE_APPROVAL * fn + COST_FALSE_REJECTION * fp)
