from pathlib import Path

import joblib
import numpy as np
import pandas as pd


MODEL_DIR = Path(__file__).resolve().parent.parent / "models"
MODEL = joblib.load(MODEL_DIR / "logistic_regression.pkl")
SCALER = joblib.load(MODEL_DIR / "scaler.pkl")


def _features(
    prices,
    market_price_per_kg,
    transit_hours,
    number_of_stops,
    competition_score,
    customer_historical_win_rate,
):
    if market_price_per_kg <= 0:
        raise ValueError("market_price_per_kg must be greater than 0")
    if transit_hours <= 0:
        raise ValueError("transit_hours must be greater than 0")
    if number_of_stops not in (0, 1, 2):
        raise ValueError("number_of_stops must be 0, 1, or 2")
    if competition_score not in (0, 1, 2):
        raise ValueError("competition_score must be 0, 1, or 2")
    if not 0 <= customer_historical_win_rate <= 1:
        raise ValueError("customer_historical_win_rate must be between 0 and 1")

    return pd.DataFrame(
        {
            "price_vs_market_pct": prices / market_price_per_kg - 1,
            "transit_hours": transit_hours,
            "number_of_stops": number_of_stops,
            "competition_score": competition_score,
            "customer_historical_win_rate": customer_historical_win_rate,
        }
    )


def _win_probabilities(prices, *quote_context):
    return MODEL.predict_proba(SCALER.transform(_features(prices, *quote_context)))[:, 1]


def predict_quote(
    quoted_price_per_kg,
    market_price_per_kg,
    transit_hours,
    number_of_stops,
    competition_score,
    customer_historical_win_rate,
):
    if quoted_price_per_kg <= 0:
        raise ValueError("quoted_price_per_kg must be greater than 0")

    return float(
        _win_probabilities(
            np.array([quoted_price_per_kg]),
            market_price_per_kg,
            transit_hours,
            number_of_stops,
            competition_score,
            customer_historical_win_rate,
        )[0]
    )


def find_optimal_quote(
    carrier_cost_per_kg,
    market_price_per_kg,
    weight_kg,
    transit_hours,
    number_of_stops,
    competition_score,
    customer_historical_win_rate,
    min_price,
    max_price,
    step=0.01,
):
    if carrier_cost_per_kg < 0:
        raise ValueError("carrier_cost_per_kg cannot be negative")
    if weight_kg <= 0:
        raise ValueError("weight_kg must be greater than 0")
    if min_price <= 0 or min_price >= max_price:
        raise ValueError("min_price must be positive and lower than max_price")
    if step <= 0:
        raise ValueError("step must be greater than 0")

    prices = np.arange(min_price, max_price + step / 2, step)
    win_probabilities = _win_probabilities(
        prices,
        market_price_per_kg,
        transit_hours,
        number_of_stops,
        competition_score,
        customer_historical_win_rate,
    )
    margins = (prices - carrier_cost_per_kg) * weight_kg
    results = pd.DataFrame(
        {
            "quoted_price_per_kg": prices,
            "win_probability": win_probabilities,
            "margin_if_won": margins,
            "expected_margin": win_probabilities * margins,
        }
    )
    return results.loc[results["expected_margin"].idxmax()], results

