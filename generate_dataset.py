from pathlib import Path
import pandas as pd
import numpy as np


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

rng = np.random.default_rng(42)


# Synthetic city demand factors

CITY_FACTORS = {
    "Chennai": 1.50,
    "Coimbatore": 1.20,
    "Madurai": 1.10,
    "Trichy": 1.00,
    "Salem": 0.90,
    "Tirunelveli": 0.80,
    "Vellore": 0.85,
    "Erode": 0.75
}


# Artificial blood group factors

BLOOD_FACTORS = {
    "A+": 0.85,
    "A-": 0.25,
    "B+": 1.00,
    "B-": 0.30,
    "AB+": 0.45,
    "AB-": 0.15,
    "O+": 1.20,
    "O-": 0.35
}


records = []


# Generate synthetic monthly records

for year in range(2020, 2027):

    for month in range(1, 13):

        seasonal_factor = (
            1 + 0.15 * np.sin(
                2 * np.pi * month / 12
            )
        )

        growth_factor = (
            1 + (year - 2020) * 0.025
        )

        for city, city_factor in CITY_FACTORS.items():

            for blood_group, blood_factor in BLOOD_FACTORS.items():

                random_variation = rng.normal(
                    0, 5
                )

                demand = (
                    80
                    * city_factor
                    * blood_factor
                    * seasonal_factor
                    * growth_factor
                    + random_variation
                )

                demand = max(
                    0,
                    int(round(demand))
                )

                records.append({

                    "year": year,

                    "month": month,

                    "city": city,

                    "blood_group": blood_group,

                    "demand_units": demand

                })


# Convert records into a DataFrame

df = pd.DataFrame(records)


# Save the synthetic dataset

file_path = DATA_DIR / "blood_demand.csv"

df.to_csv(
    file_path,
    index=False
)


# Display dataset information

print("\n===================================")

print(" LifeLink Dataset Generation")

print("===================================")

print("Dataset generated successfully!")

print("Total records:", len(df))

print("Total columns:", len(df.columns))

print("Dataset location:", file_path)

print("\nSample records:\n")

print(df.head(10).to_string(index=False))

print("\nIMPORTANT: This dataset is synthetic.")

print("It is not real hospital demand data.")