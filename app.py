"""Streamlit app: cost-sensitive credit decision for one applicant (UCI Statlog German credit)."""

from pathlib import Path
from typing import NamedTuple

import joblib
import pandas as pd
import streamlit as st
from sklearn.model_selection import TunedThresholdClassifierCV

from credit_schema import (
    CATEGORY_LABELS,
    COST_FALSE_APPROVAL,
    COST_FALSE_REJECTION,
    FEATURES,
)

MODEL_PATH = Path(__file__).parent / "models" / "credit_model.joblib"
UNDEFINED_SCALE = (
    "Coded 1–4 in the source data; the dataset documentation does not define the bands."
)


class NumberField(NamedTuple):
    label: str
    min_value: int
    max_value: int
    default: int
    step: int = 1
    help: str | None = None


NUMBER_FIELDS: dict[str, NumberField] = {
    "duration_months": NumberField("Duration (months)", 4, 72, 18),
    "credit_amount": NumberField("Credit amount (DM)", 250, 20000, 2320, step=50),
    "installment_rate_pct": NumberField(
        "Installment rate, % of disposable income (scale 1–4)",
        1,
        4,
        3,
        help=UNDEFINED_SCALE,
    ),
    "residence_since": NumberField(
        "Present residence since (scale 1–4)", 1, 4, 3, help=UNDEFINED_SCALE
    ),
    "age": NumberField("Age (years)", 18, 80, 33),
    "existing_credits": NumberField("Existing credits at this bank", 1, 4, 1),
    "people_liable": NumberField("People the applicant supports", 1, 2, 1),
}

CHOICE_FIELDS: dict[str, tuple[str, str]] = {
    "checking_account": ("Checking account balance", "A14"),
    "savings": ("Savings", "A61"),
    "credit_history": ("Credit history", "A32"),
    "other_debtors": ("Other debtors / guarantors", "A101"),
    "other_installment_plans": ("Other installment plans", "A143"),
    "purpose": ("Purpose", "A43"),
    "employment_since": ("Employed since", "A73"),
    "job": ("Job", "A173"),
    "housing": ("Housing", "A152"),
    "property": ("Most valuable property", "A123"),
    "telephone": ("Telephone", "A191"),
}

SECTIONS: dict[str, list[str]] = {
    "Account": [
        "checking_account",
        "savings",
        "credit_history",
        "existing_credits",
        "other_installment_plans",
        "other_debtors",
    ],
    "Loan": ["purpose", "credit_amount", "duration_months", "installment_rate_pct"],
    "Applicant": [
        "age",
        "employment_since",
        "job",
        "housing",
        "residence_since",
        "property",
        "people_liable",
        "telephone",
    ],
}


@st.cache_resource
def load_model() -> TunedThresholdClassifierCV:
    return joblib.load(MODEL_PATH)


def input_widget(column: str) -> int | str:
    if column in NUMBER_FIELDS:
        field = NUMBER_FIELDS[column]
        return st.number_input(
            field.label,
            min_value=field.min_value,
            max_value=field.max_value,
            value=field.default,
            step=field.step,
            help=field.help,
        )
    label, default = CHOICE_FIELDS[column]
    codes = list(CATEGORY_LABELS[column])
    return st.selectbox(
        label,
        codes,
        index=codes.index(default),
        format_func=CATEGORY_LABELS[column].__getitem__,
    )


def display_value(column: str, value: int | str) -> str:
    if column in CATEGORY_LABELS:
        return CATEGORY_LABELS[column][str(value)]
    return str(value)


def field_label(column: str) -> str:
    if column in NUMBER_FIELDS:
        return NUMBER_FIELDS[column].label
    return CHOICE_FIELDS[column][0]


def show_result(model: TunedThresholdClassifierCV, applicant: pd.DataFrame) -> None:
    p_bad = float(model.predict_proba(applicant)[0, 1])
    threshold = float(model.best_threshold_)
    decline = bool(model.predict(applicant)[0])

    if decline:
        st.error(
            f"Decline — P(bad) {p_bad:.1%} is at or above the cut-off {threshold:.1%}"
        )
    else:
        st.success(f"Approve — P(bad) {p_bad:.1%} is below the cut-off {threshold:.1%}")

    approve_cost = COST_FALSE_APPROVAL * p_bad
    decline_cost = COST_FALSE_REJECTION * (1 - p_bad)
    col_p, col_approve, col_decline = st.columns(3)
    col_p.metric("P(bad applicant)", f"{p_bad:.1%}")
    col_approve.metric("Expected cost if approved", f"{approve_cost:.2f}")
    col_decline.metric("Expected cost if declined", f"{decline_cost:.2f}")

    break_even = COST_FALSE_REJECTION / (COST_FALSE_APPROVAL + COST_FALSE_REJECTION)
    st.caption(
        f"Approving a bad applicant costs {COST_FALSE_APPROVAL}, declining a good one costs "
        f"{COST_FALSE_REJECTION}. On costs alone, declining pays off above P(bad) = "
        f"{break_even:.1%}. The model's cut-off ({threshold:.1%}) was tuned on training data "
        "to minimise the same cost, so it also corrects for imperfect probabilities."
    )

    with st.expander("Applicant data sent to the model"):
        summary = pd.DataFrame(
            {
                "Field": [field_label(c) for c in FEATURES],
                "Value": [display_value(c, applicant.at[0, c]) for c in FEATURES],
            }
        )
        st.dataframe(summary, hide_index=True, width="stretch")


def main() -> None:
    st.set_page_config(page_title="Credit decision", page_icon="🏦")
    st.title("Credit decision")
    st.write(
        "Approve or decline one loan applicant, using a model trained on the UCI Statlog "
        "German credit data with a 5 : 1 cost rule. Sex and nationality are not used."
    )
    st.caption(
        "Fields start with a typical applicant from the data — change any of them."
    )

    model = load_model()
    values: dict[str, int | str] = {}
    with st.form("applicant"):
        for title, columns in SECTIONS.items():
            st.subheader(title)
            left, right = st.columns(2)
            for i, column in enumerate(columns):
                with left if i % 2 == 0 else right:
                    values[column] = input_widget(column)
        submitted = st.form_submit_button(
            "Assess applicant", type="primary", width="stretch"
        )

    if submitted:
        applicant = pd.DataFrame([values], columns=FEATURES)
        show_result(model, applicant)


if __name__ == "__main__":
    main()
