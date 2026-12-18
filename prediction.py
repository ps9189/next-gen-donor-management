from pathlib import Path
from functools import lru_cache

import calendar
import json
import joblib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR / "ml" / "demand_model.joblib"
)

METRICS_PATH = (
    BASE_DIR / "ml" / "model_metrics.json"
)


CITIES = [

    "Chennai",

    "Coimbatore",

    "Madurai",

    "Trichy",

    "Salem",

    "Tirunelveli",

    "Vellore",

    "Erode"

]


BLOOD_GROUPS = [

    "A+", "A-",

    "B+", "B-",

    "AB+", "AB-",

    "O+", "O-"

]


YEARS = [2026, 2027]


MONTHS = [

    {
        "value": month,
        "label": calendar.month_name[month]
    }

    for month in range(1, 13)

]


# Check whether the model is available

def model_is_ready():

    return (
        MODEL_PATH.exists()
        and METRICS_PATH.exists()
    )


# Load the locally generated model

@lru_cache(maxsize=1)
def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            "Train the machine learning model first."
        )

    return joblib.load(MODEL_PATH)


# Load model evaluation metrics

def get_model_metrics():

    if not METRICS_PATH.exists():

        return None

    with open(

        METRICS_PATH,

        "r",

        encoding="utf-8"

    ) as file:

        return json.load(file)


# Generate prediction

def predict_demand(
    city,
    blood_group,
    month,
    year
):

    if city not in CITIES:

        raise ValueError("Invalid city.")

    if blood_group not in BLOOD_GROUPS:

        raise ValueError("Invalid blood group.")

    if month not in range(1, 13):

        raise ValueError("Invalid month.")

    if year not in YEARS:

        raise ValueError("Invalid year.")


    model = load_model()


    # Create prediction input

    input_data = pd.DataFrame([{

        "year": year,

        "month": month,

        "city": city,

        "blood_group": blood_group

    }])


    # Predict selected month

    predicted_value = model.predict(
        input_data
    )[0]

    predicted_units = max(

        0,

        int(round(predicted_value))

    )


    # Generate full-year monthly predictions

    monthly_input = pd.DataFrame([

        {

            "year": year,

            "month": month_number,

            "city": city,

            "blood_group": blood_group

        }

        for month_number in range(1, 13)

    ])


    monthly_predictions = model.predict(
        monthly_input
    )


    monthly_values = [

        max(0, int(round(value)))

        for value in monthly_predictions

    ]


    # Return prediction results

    return {

        "city": city,

        "blood_group": blood_group,

        "month": month,

        "month_name": calendar.month_name[month],

        "year": year,

        "predicted_units": predicted_units,

        "monthly_labels": [

            calendar.month_abbr[number]

            for number in range(1, 13)

        ],

        "monthly_values": monthly_values,

        "annual_estimate": sum(monthly_values),

        "average_monthly_units": round(

            sum(monthly_values) / 12,

            1

        )

    }