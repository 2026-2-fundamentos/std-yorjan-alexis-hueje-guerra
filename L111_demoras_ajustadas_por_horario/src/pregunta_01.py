from pathlib import Path

import pandas as pd


ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "flights_by_carrier_day_hour.csv.gz"
SUBMISSION_DIR = ACTIVITY_DIR / "submission"


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(INPUT_FILE)

    nacional = df.groupby("scheduled_departure_hour").agg(
        operated_flights=("operated_flights", "sum"),
        delayed_departure_15_flights=("delayed_departure_15_flights", "sum"),
    )
    nacional["delay_rate"] = (
        nacional["delayed_departure_15_flights"] / nacional["operated_flights"]
    )
    nacional = nacional.reindex(range(24), fill_value=0).rename_axis(
        "scheduled_departure_hour"
    ).reset_index()
    hourly_delay_rates = nacional[[
        "scheduled_departure_hour",
        "operated_flights",
        "delayed_departure_15_flights",
        "delay_rate",
    ]]

    tasas = nacional.set_index("scheduled_departure_hour")["delay_rate"]
    por_hora = df.copy()
    por_hora["expected_delayed_flights"] = (
        por_hora["operated_flights"]
        * por_hora["scheduled_departure_hour"].map(tasas)
    )

    carriers = por_hora.groupby("reporting_airline").agg(
        operated_flights=("operated_flights", "sum"),
        delayed_departure_15_flights=("delayed_departure_15_flights", "sum"),
        expected_delayed_flights=("expected_delayed_flights", "sum"),
    ).reset_index()
    carriers = carriers.loc[carriers["operated_flights"] >= 100000].copy()
    carriers["delay_rate"] = (
        carriers["delayed_departure_15_flights"] / carriers["operated_flights"]
    )
    carriers["observed_to_expected_ratio"] = (
        carriers["delayed_departure_15_flights"] / carriers["expected_delayed_flights"]
    )
    carriers["crude_rank"] = carriers["delay_rate"].rank(
        ascending=False, method="min"
    ).astype(int)
    carriers["adjusted_rank"] = carriers["observed_to_expected_ratio"].rank(
        ascending=False, method="min"
    ).astype(int)
    carriers = carriers.sort_values("adjusted_rank")[[
        "reporting_airline",
        "operated_flights",
        "delayed_departure_15_flights",
        "delay_rate",
        "expected_delayed_flights",
        "observed_to_expected_ratio",
        "crude_rank",
        "adjusted_rank",
    ]].reset_index(drop=True)

    SUBMISSION_DIR.mkdir(parents=True, exist_ok=True)
    hourly_delay_rates.to_csv(SUBMISSION_DIR / "hourly_delay_rates.csv", index=False)
    carriers.to_csv(SUBMISSION_DIR / "carrier_adjusted_delays.csv", index=False)
    return hourly_delay_rates, carriers
