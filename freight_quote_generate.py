from math import atan2, cos, radians, sin, sqrt
from pathlib import Path

import numpy as np
import pandas as pd


N_QUOTES = 5_000
SEED = 42
OUTPUT_PATH = Path(__file__).resolve().parent / "data" / "synthetic_freight_quotes.parquet"

AIRPORTS = {
    "FRA": (50.0379, 8.5622), "AMS": (52.3105, 4.7683), "LHR": (51.4700, -0.4543),
    "CDG": (49.0097, 2.5479), "HKG": (22.3080, 113.9185), "PVG": (31.1443, 121.8083),
    "ICN": (37.4602, 126.4407), "NRT": (35.7647, 140.3864), "SIN": (1.3644, 103.9915),
    "ORD": (41.9742, -87.9073), "JFK": (40.6413, -73.7781), "MIA": (25.7959, -80.2870),
    "LAX": (33.9416, -118.4085), "DXB": (25.2532, 55.3657), "DOH": (25.2731, 51.6081),
    "MEX": (19.4363, -99.0721), "GRU": (-23.4356, -46.4731), "JNB": (-26.1392, 28.2460),
    "SYD": (-33.9399, 151.1753), "BOM": (19.0887, 72.8679), "DEL": (28.5562, 77.1000),
    "BKK": (13.6900, 100.7501), "IST": (41.2753, 28.7519), "MAD": (40.4936, -3.5668),
    "MXP": (45.6306, 8.7281), "VIE": (48.1103, 16.5697), "ANC": (61.1743, -149.9963),
    "CGK": (-6.1256, 106.6559), "TPE": (25.0777, 121.2328), "LAS": (36.0840, -115.1537),
}
AIRLINES = [
    "Lufthansa Cargo", "Emirates SkyCargo", "Cathay Cargo", "Qatar Airways Cargo",
    "Cargolux", "Korean Air Cargo", "Singapore Airlines Cargo", "Air France-KLM Cargo",
    "China Airlines Cargo", "Turkish Cargo", "Etihad Cargo", "AirBridgeCargo",
    "United Cargo", "American Airlines Cargo", "Nippon Cargo Airlines",
]
CUSTOMER_SEGMENTS = ["SME Forwarder", "Enterprise Forwarder", "Global Forwarder", "Broker/Reseller"]
SEGMENT_WEIGHTS = [0.40, 0.30, 0.20, 0.10]
COMPETITION_LEVELS = ["Low", "Medium", "High"]
COMPETITION_SCORES = {level: score for score, level in enumerate(COMPETITION_LEVELS)}


def haversine_km(lat1, lon1, lat2, lon2):
    latitude1, latitude2 = radians(lat1), radians(lat2)
    latitude_delta = radians(lat2 - lat1)
    longitude_delta = radians(lon2 - lon1)
    a = sin(latitude_delta / 2) ** 2 + cos(latitude1) * cos(latitude2) * sin(longitude_delta / 2) ** 2
    return 12_742 * atan2(sqrt(a), sqrt(1 - a))


def _sample_stops(rng, distance):
    probabilities = [0.80, 0.17, 0.03] if distance < 3_000 else (
        [0.45, 0.42, 0.13] if distance < 8_000 else [0.20, 0.50, 0.30]
    )
    return rng.choice([0, 1, 2], p=probabilities)


def _sample_competition(rng, distance):
    probabilities = [0.15, 0.35, 0.50] if distance < 4_000 else (
        [0.30, 0.45, 0.25] if distance < 9_000 else [0.50, 0.35, 0.15]
    )
    return rng.choice(COMPETITION_LEVELS, p=probabilities)


def _base_rate(rng, distance):
    mean, deviation = (4.0, 0.45) if distance < 3_000 else (
        (3.0, 0.35) if distance < 8_000 else (2.4, 0.30)
    )
    return rng.normal(mean, deviation)


def generate_quotes(n_quotes=N_QUOTES, seed=SEED):
    if n_quotes <= 0:
        raise ValueError("n_quotes must be greater than 0")

    rng = np.random.default_rng(seed)
    dates = pd.date_range(end="2026-08-13", periods=730, freq="D")
    date_weights = np.linspace(0.6, 1.4, len(dates))
    quote_dates = pd.to_datetime(rng.choice(dates, size=n_quotes, p=date_weights / date_weights.sum()))

    routes = [rng.choice(tuple(AIRPORTS), size=2, replace=False) for _ in range(n_quotes)]
    origins, destinations = map(list, zip(*routes))
    distances = np.array(
        [haversine_km(*AIRPORTS[origin], *AIRPORTS[destination]) for origin, destination in routes]
    )

    weight_kg = np.clip(rng.lognormal(mean=6.3, sigma=1.1, size=n_quotes), 45, 25_000)
    airlines = rng.choice(AIRLINES, size=n_quotes)
    stops = np.array([_sample_stops(rng, distance) for distance in distances])
    transit_hours = np.clip(
        distances / 800 + stops * rng.uniform(2, 8, size=n_quotes) + rng.normal(0, 1.5, size=n_quotes),
        1.5,
        None,
    ).round(1)

    competition = np.array([_sample_competition(rng, distance) for distance in distances])
    competition_scores = np.array([COMPETITION_SCORES[level] for level in competition])
    customer_segments = rng.choice(CUSTOMER_SEGMENTS, size=n_quotes, p=SEGMENT_WEIGHTS)
    beta_parameters = {
        "SME Forwarder": (2.5, 3.5),
        "Enterprise Forwarder": (3.0, 3.0),
        "Global Forwarder": (3.5, 2.5),
        "Broker/Reseller": (2.0, 4.0),
    }
    historical_win_rates = np.array(
        [rng.beta(*beta_parameters[segment]) for segment in customer_segments]
    ).round(3)

    base_rates = np.clip([_base_rate(rng, distance) for distance in distances], 1.0, None)
    weight_discount = 1 - 0.15 * np.clip(np.log10(weight_kg / 45), 0, None) / np.log10(25_000 / 45)
    months = pd.DatetimeIndex(quote_dates).month.to_numpy()
    seasonality = 1 + 0.10 * np.sin((months - 1) / 12 * 2 * np.pi) + 0.05 * np.isin(months, [11, 12])
    market_prices = np.clip(
        base_rates
        * weight_discount
        * (1 - 0.06 * competition_scores)
        * seasonality
        * rng.normal(1.0, 0.07, size=n_quotes),
        0.8,
        None,
    ).round(3)

    markup_bias = {
        "SME Forwarder": 0.04,
        "Enterprise Forwarder": 0.00,
        "Global Forwarder": -0.02,
        "Broker/Reseller": 0.06,
    }
    markup = (
        np.array([markup_bias[segment] for segment in customer_segments])
        - 0.05 * competition_scores
        - 0.10 * (historical_win_rates - 0.5)
        + rng.normal(0, 0.06, size=n_quotes)
    )
    quoted_prices = np.clip(market_prices * (1 + markup), 0.5, None).round(3)
    price_vs_market = quoted_prices / market_prices - 1
    win_scores = (
        -4 * price_vs_market
        - 0.015 * transit_hours
        - 0.40 * stops
        - 0.35 * competition_scores
        + 1.2 * historical_win_rates
        + rng.normal(0, 0.5, size=n_quotes)
    )
    win_probabilities = 1 / (1 + np.exp(-win_scores))

    quotes = pd.DataFrame(
        {
            "quote_id": [f"Q-{index:010X}" for index in range(1, n_quotes + 1)],
            "quote_date": quote_dates,
            "origin_airport": origins,
            "destination_airport": destinations,
            "weight_kg": weight_kg.round(1),
            "distance_km": distances.round(1),
            "airline": airlines,
            "transit_hours": transit_hours,
            "number_of_stops": stops.astype("int8"),
            "market_price_per_kg": market_prices,
            "quoted_price_per_kg": quoted_prices,
            "price_vs_market_pct": price_vs_market.round(4),
            "customer_segment": customer_segments,
            "customer_historical_win_rate": historical_win_rates,
            "route_competition": pd.Categorical(competition, categories=COMPETITION_LEVELS, ordered=True),
            "true_win_probability": win_probabilities.round(4),
            "won": rng.binomial(1, win_probabilities).astype(bool),
        }
    )
    for column in ("origin_airport", "destination_airport", "airline", "customer_segment"):
        quotes[column] = quotes[column].astype("category")
    return quotes.sort_values("quote_date").reset_index(drop=True)


def main():
    quotes = generate_quotes()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    quotes.to_parquet(OUTPUT_PATH, engine="pyarrow", index=False)
    print(f"Saved {len(quotes):,} quotes to {OUTPUT_PATH} ({quotes['won'].mean():.1%} won).")


if __name__ == "__main__":
    main()
