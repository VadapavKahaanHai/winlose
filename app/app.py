import sys
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st


ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.pricing import find_optimal_quote


st.set_page_config(
    page_title="RateDeck — Freight quote optimizer",
    page_icon="↗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #13231d;
        --muted: #64736c;
        --paper: #f4f7f5;
        --card: #ffffff;
        --line: #d9e1dc;
        --blue: #3454d1;
        --orange: #f15a38;
    }

    .stApp {
        background:
            linear-gradient(90deg, rgba(52, 84, 209, .035) 1px, transparent 1px),
            linear-gradient(rgba(52, 84, 209, .035) 1px, transparent 1px),
            var(--paper);
        background-size: 32px 32px;
        color: var(--ink);
    }

    html, body, [class*="css"] {
        font-family: "Segoe UI", Arial, sans-serif;
    }

    #MainMenu, footer { visibility: hidden; }
    header { background: transparent !important; }
    .block-container { max-width: 1240px; padding: 1.5rem 2rem 3rem; }

    .topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 1rem;
        border-bottom: 1px solid var(--line);
    }

    .brand {
        color: var(--ink);
        font: 800 1rem/1 "Arial Narrow", "Segoe UI", sans-serif;
        letter-spacing: .12em;
        text-transform: uppercase;
    }

    .brand-mark { color: var(--orange); margin-right: .45rem; }

    .model-status {
        display: flex;
        align-items: center;
        gap: .45rem;
        color: var(--muted);
        font-size: .76rem;
        font-weight: 650;
    }

    .status-dot {
        width: .5rem;
        height: .5rem;
        border-radius: 50%;
        background: #2aa66a;
        box-shadow: 0 0 0 4px rgba(42, 166, 106, .12);
    }

    .hero { padding: 3.6rem 0 2.6rem; }

    .kicker, .section-kicker, .metric-label, .decision-label {
        color: var(--blue);
        font: 800 .72rem/1.2 "Arial Narrow", "Segoe UI", sans-serif;
        letter-spacing: .14em;
        text-transform: uppercase;
    }

    .hero h1 {
        max-width: 820px;
        margin: .8rem 0 1rem;
        color: var(--ink);
        font: 800 clamp(3rem, 7vw, 6.25rem)/.88 "Arial Narrow", "Segoe UI", sans-serif;
        letter-spacing: -.065em;
        text-transform: uppercase;
    }

    .hero h1 em { color: var(--orange); font-style: normal; }

    .hero-copy {
        max-width: 610px;
        color: var(--muted);
        font-size: 1.05rem;
        line-height: 1.65;
    }

    .section-head { margin-bottom: .8rem; }
    .section-head h2 {
        margin: .3rem 0 0;
        color: var(--ink);
        font: 750 1.55rem/1.2 "Arial Narrow", "Segoe UI", sans-serif;
        letter-spacing: -.025em;
        text-transform: uppercase;
    }

    div[data-testid="stForm"] {
        padding: 1.35rem 1.4rem 1.5rem;
        border: 1px solid var(--line);
        border-radius: 4px;
        background: rgba(255, 255, 255, .86);
        box-shadow: 7px 7px 0 #dce4df;
    }

    div[data-testid="stForm"] h3 {
        margin: .15rem 0 .6rem;
        color: var(--ink);
        font: 800 .79rem/1 "Arial Narrow", "Segoe UI", sans-serif;
        letter-spacing: .1em;
        text-transform: uppercase;
    }

    div[data-testid="stForm"] hr { margin: 1rem 0; border-color: var(--line); }

    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        border-color: #cbd5cf !important;
        border-radius: 3px !important;
        background: #fff !important;
    }

    label p { color: #3f5048; font-size: .85rem !important; font-weight: 650; }

    div.stButton > button,
    div[data-testid="stFormSubmitButton"] > button {
        width: 100%;
        min-height: 3rem;
        border: 1px solid var(--ink);
        border-radius: 3px;
        background: var(--ink);
        color: #fff;
        font-weight: 750;
        transition: transform .15s ease, box-shadow .15s ease;
    }

    div.stButton > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover {
        border-color: var(--orange);
        background: var(--orange);
        color: #fff;
        transform: translate(-2px, -2px);
        box-shadow: 4px 4px 0 var(--ink);
    }

    div.stButton > button:focus-visible,
    div[data-testid="stFormSubmitButton"] > button:focus-visible {
        outline: 3px solid rgba(52, 84, 209, .35);
        outline-offset: 3px;
    }

    .empty-state {
        min-height: 520px;
        display: grid;
        align-content: center;
        padding: 2rem;
        border: 1px dashed #aebcb4;
        border-radius: 4px;
        background: rgba(255, 255, 255, .48);
    }

    .route-line {
        position: relative;
        width: min(100%, 380px);
        height: 2px;
        margin-bottom: 2rem;
        border-top: 2px dashed #aebcb4;
    }

    .route-line::before, .route-line::after {
        content: "";
        position: absolute;
        top: -7px;
        width: 12px;
        height: 12px;
        border-radius: 50%;
    }

    .route-line::before { left: 0; background: var(--blue); }
    .route-line::after { right: 0; background: var(--orange); }

    .empty-state h3 {
        margin: 0 0 .6rem;
        color: var(--ink);
        font: 800 2rem/1 "Arial Narrow", "Segoe UI", sans-serif;
        letter-spacing: -.03em;
        text-transform: uppercase;
    }

    .empty-state p { max-width: 450px; margin: 0; color: var(--muted); line-height: 1.6; }

    .decision-card {
        position: relative;
        overflow: hidden;
        padding: 1.7rem;
        border: 1px solid #bfcbed;
        border-radius: 4px;
        background: #fff;
        color: var(--ink);
        box-shadow: 8px 8px 0 #cfd7ed;
    }

    .decision-card::after {
        content: "↗";
        position: absolute;
        right: 1rem;
        bottom: -2.4rem;
        color: rgba(52, 84, 209, .08);
        font: 800 10rem/1 "Arial Narrow", sans-serif;
    }

    .decision-label { color: var(--blue); }
    .decision-value {
        margin: .55rem 0 .35rem;
        font: 800 clamp(3.8rem, 7vw, 6.5rem)/.9 "Arial Narrow", "Segoe UI", sans-serif;
        letter-spacing: -.06em;
    }

    .decision-value small { font-size: 1rem; letter-spacing: 0; }
    .decision-note { color: var(--muted); font-size: .9rem; }

    .metric-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        margin-top: 1.4rem;
        border: 1px solid var(--line);
        border-right: 0;
        background: #fff;
    }

    .metric { min-width: 0; padding: 1.1rem; border-right: 1px solid var(--line); }
    .metric-label { color: var(--muted); }
    .metric-value {
        margin-top: .4rem;
        color: var(--ink);
        font: 800 clamp(1.35rem, 3vw, 2rem)/1 "Arial Narrow", "Segoe UI", sans-serif;
        letter-spacing: -.035em;
    }

    .insight {
        margin: 1rem 0 1.5rem;
        padding: 1rem 1.1rem;
        border-left: 4px solid var(--orange);
        background: #fff;
        color: #45564e;
        line-height: 1.55;
    }

    .insight strong { color: var(--ink); }

    div[data-testid="stPlotlyChart"] {
        padding: .35rem;
        border: 1px solid var(--line);
        border-radius: 4px;
        background: #fff;
    }

    div[data-testid="stDataFrame"] { border: 1px solid var(--line); }

    .method {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        margin-top: 4rem;
        border-top: 1px solid var(--line);
        border-left: 1px solid var(--line);
    }

    .method-step { padding: 1.5rem; border-right: 1px solid var(--line); border-bottom: 1px solid var(--line); }
    .method-step span { color: var(--orange); font: 800 .74rem/1 "Arial Narrow", sans-serif; letter-spacing: .12em; }
    .method-step h3 { margin: .65rem 0 .45rem; color: var(--ink); text-transform: uppercase; }
    .method-step p { margin: 0; color: var(--muted); font-size: .88rem; line-height: 1.55; }

    .custom-footer { margin-top: 2rem; color: #7b8982; font-size: .75rem; }

    @media (max-width: 760px) {
        .block-container { padding: 1rem 1rem 2rem; }
        .hero { padding: 2.5rem 0 2rem; }
        .hero h1 { font-size: clamp(2.9rem, 15vw, 4.4rem); }
        .model-status { display: none; }
        .metric-grid, .method { grid-template-columns: 1fr; }
        .metric { border-bottom: 1px solid var(--line); }
        .empty-state { min-height: 320px; }
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { scroll-behavior: auto !important; transition: none !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="topbar">
        <div class="brand"><span class="brand-mark">↗</span> RateDeck</div>
        <div class="model-status"><span class="status-dot"></span> Pricing model ready</div>
    </div>
    <section class="hero">
        <div class="kicker">Freight pricing desk / Decision support</div>
        <h1>Name the price<br>that still <em>wins.</em></h1>
    </section>
    """,
    unsafe_allow_html=True,
)

input_col, result_col = st.columns([0.38, 0.62], gap="large")

with input_col:
    st.markdown(
        """
        <div class="section-head">
            <div class="section-kicker">Quote worksheet</div>
            <h2>Shipment inputs</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("quote_form"):
        st.markdown("### Shipment")
        weight_kg = st.number_input(
            "Chargeable weight (kg)", min_value=1.0, max_value=25_000.0, value=1_000.0, step=50.0
        )
        transit_col, stops_col = st.columns(2)
        with transit_col:
            transit_hours = st.number_input(
                "Transit time (hours)", min_value=1.0, max_value=200.0, value=20.0, step=1.0
            )
        with stops_col:
            number_of_stops = st.selectbox("Stops", options=[0, 1, 2], index=1)

        st.divider()
        st.markdown("### Lane economics")
        market_col, cost_col = st.columns(2)
        with market_col:
            market_price_per_kg = st.number_input(
                "Market rate (€/kg)", min_value=0.10, value=2.00, step=0.05, format="%.2f"
            )
        with cost_col:
            carrier_cost_per_kg = st.number_input(
                "Carrier cost (€/kg)", min_value=0.10, value=1.40, step=0.05, format="%.2f"
            )

        competition_label = st.selectbox(
            "Route competition", options=["Low", "Medium", "High"], index=2
        )
        historical_win_rate_percent = st.slider(
            "Customer historical win rate", min_value=0, max_value=100, value=55, step=1, format="%d%%"
        )

        st.divider()
        st.markdown("### Search range")
        min_col, max_col = st.columns(2)
        with min_col:
            min_price = st.number_input(
                "Minimum (€/kg)", min_value=0.10, value=1.45, step=0.05, format="%.2f"
            )
        with max_col:
            max_price = st.number_input(
                "Maximum (€/kg)", min_value=0.10, value=2.60, step=0.05, format="%.2f"
            )

        optimize_button = st.form_submit_button("Find the best quote  →", width="stretch")

if "optimization" not in st.session_state:
    st.session_state.optimization = None

if optimize_button:
    if min_price >= max_price:
        st.error("Set the maximum quote above the minimum quote.")
    elif carrier_cost_per_kg >= max_price:
        st.error("Set the maximum quote above the carrier cost.")
    else:
        optimal_quote, quote_results = find_optimal_quote(
            carrier_cost_per_kg=carrier_cost_per_kg,
            market_price_per_kg=market_price_per_kg,
            weight_kg=weight_kg,
            transit_hours=transit_hours,
            number_of_stops=number_of_stops,
            competition_score={"Low": 0, "Medium": 1, "High": 2}[competition_label],
            customer_historical_win_rate=historical_win_rate_percent / 100,
            min_price=min_price,
            max_price=max_price,
            step=0.01,
        )
        st.session_state.optimization = (optimal_quote, quote_results, market_price_per_kg)

with result_col:
    st.markdown(
        """
        <div class="section-head">
            <div class="section-kicker">Pricing decision</div>
            <h2>Recommended quote</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.optimization is None:
        st.markdown(
            """
            <div class="empty-state">
                <div class="route-line"></div>
                <h3>Your route starts here</h3>
                <p>Complete the quote worksheet and run the model. The recommendation,
                margin outlook and nearby price scenarios will appear here.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        optimal_quote, quote_results, submitted_market_price = st.session_state.optimization
        recommended_price = float(optimal_quote["quoted_price_per_kg"])
        win_probability = float(optimal_quote["win_probability"])
        margin_if_won = float(optimal_quote["margin_if_won"])
        expected_margin = float(optimal_quote["expected_margin"])
        market_difference = recommended_price / submitted_market_price - 1
        market_position = (
            f"{abs(market_difference):.1%} {'above' if market_difference >= 0 else 'below'} market"
        )

        st.markdown(
            f"""
            <div class="decision-card">
                <div class="decision-label">Recommended sell rate</div>
                <div class="decision-value">€{recommended_price:.2f}<small> / kg</small></div>
                <div class="decision-note">Expected-margin optimum · {market_position}</div>
            </div>
            <div class="metric-grid">
                <div class="metric">
                    <div class="metric-label">Win probability</div>
                    <div class="metric-value">{win_probability:.1%}</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Margin if won</div>
                    <div class="metric-value">€{margin_if_won:,.0f}</div>
                </div>
                <div class="metric">
                    <div class="metric-label">Expected margin</div>
                    <div class="metric-value">€{expected_margin:,.0f}</div>
                </div>
            </div>
            <div class="insight">
                Quote <strong>€{recommended_price:.2f}/kg</strong> for the best modeled return.
                The estimated <strong>{win_probability:.1%} chance of conversion</strong>
                produces <strong>€{expected_margin:,.0f} in probability-adjusted margin</strong>.
            </div>
            """,
            unsafe_allow_html=True,
        )

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=quote_results["quoted_price_per_kg"],
                y=quote_results["expected_margin"],
                mode="lines",
                name="Expected margin",
                line={"width": 3, "color": "#3454d1"},
                fill="tozeroy",
                fillcolor="rgba(52, 84, 209, .08)",
                hovertemplate="€%{x:.2f}/kg<br>€%{y:,.0f} expected<extra></extra>",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[recommended_price],
                y=[expected_margin],
                mode="markers",
                name="Recommendation",
                marker={"size": 12, "color": "#f15a38", "line": {"color": "#ffffff", "width": 2}},
                hovertemplate="Recommended<br>€%{x:.2f}/kg<extra></extra>",
            )
        )
        fig.update_layout(
            title={"text": "Expected margin across the quote range", "font": {"size": 17, "color": "#13231d"}},
            xaxis_title="Quote price (€/kg)",
            yaxis_title="Expected margin (€)",
            height=350,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin={"l": 20, "r": 20, "t": 60, "b": 20},
            font={"color": "#64736c", "family": "Segoe UI, Arial, sans-serif"},
            xaxis={"gridcolor": "#e8eeea", "zeroline": False},
            yaxis={"gridcolor": "#e8eeea", "zeroline": False},
            legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
            hoverlabel={"bgcolor": "#ffffff", "font_color": "#13231d", "bordercolor": "#d9e1dc"},
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

        st.markdown(
            """
            <div class="section-head" style="margin-top:1.5rem">
                <div class="section-kicker">Price sensitivity</div>
                <h2>Nearby scenarios</h2>
            </div>
            """,
            unsafe_allow_html=True,
        )
        nearby_quotes = quote_results.loc[
            quote_results["quoted_price_per_kg"].sub(recommended_price).abs().nsmallest(7).index,
            ["quoted_price_per_kg", "win_probability", "margin_if_won", "expected_margin"],
        ].sort_values("quoted_price_per_kg")
        st.dataframe(
            nearby_quotes,
            column_config={
                "quoted_price_per_kg": st.column_config.NumberColumn("Quote", format="€%.2f/kg"),
                "win_probability": st.column_config.NumberColumn("Win chance", format="percent"),
                "margin_if_won": st.column_config.NumberColumn("Won margin", format="euro", step=1),
                "expected_margin": st.column_config.NumberColumn("Expected", format="euro", step=1),
            },
            hide_index=True,
            width="stretch",
        )

st.markdown(
    """
    <section class="method">
        <div class="method-step"><span>01 / PREDICT</span><h3>Read the lane</h3><p>Estimate conversion from price, transit, stops, competition and customer history.</p></div>
        <div class="method-step"><span>02 / TEST</span><h3>Run the range</h3><p>Score every candidate rate against the same shipment and market conditions.</p></div>
        <div class="method-step"><span>03 / DECIDE</span><h3>Protect margin</h3><p>Choose the rate with the highest probability-adjusted gross margin.</p></div>
    </section>
    <div class="custom-footer">Prototype trained on synthetic air-freight data · No proprietary customer data used.</div>
    """,
    unsafe_allow_html=True,
)
