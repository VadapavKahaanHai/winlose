from freight_quote_generate import generate_quotes
from src.pricing import find_optimal_quote, predict_quote


def main():
    probability = predict_quote(2.0, 2.0, 20, 1, 2, 0.55)
    optimal_quote, results = find_optimal_quote(1.4, 2.0, 1_000, 20, 1, 2, 0.55, 1.45, 2.5)
    quotes = generate_quotes(20, seed=42)

    assert 0 <= probability <= 1
    assert optimal_quote["expected_margin"] == results["expected_margin"].max()
    assert len(quotes) == 20 and quotes["quote_id"].is_unique


if __name__ == "__main__":
    main()
    print("All checks passed.")
