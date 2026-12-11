import streamlit as st
import pandas as pd
import joblib
import math
from datetime import date, timedelta
from pathlib import Path

st.set_page_config(
    page_title="Ticket Price Predictor + Buy/Wait Recommendation Engine",
    page_icon="$",
)

st.markdown(
    """
    <style>
    /* Page background and main container */
    .stApp {
        background-color: #ffffff;
        background-image:
            linear-gradient(rgba(60, 130, 150, 0.08) 1px, transparent 1px),
            linear-gradient(90deg, rgba(60, 130, 150, 0.08) 1px, transparent 1px);
        background-size: 24px 24px;
    }
    .main .block-container {
        max-width: 760px;
        margin: 0 auto;
        padding-top: 2rem;
        padding-bottom: 2rem;
        background: rgba(255, 255, 255, 0.92);
        border-radius: 12px;
    }

    /* Title and subtitle */
    h1 {
        text-align: center;
    }
    .subtitle {
        text-align: center;
        font-family: "Lato", sans-serif;
        font-size: 26px !important;
        font-style: italic;
        font-weight: 700;
        margin-top: -12px;
        margin-bottom: 24px;
        color: #4F5B66;
    }

    /* Single unified rule controlling ALL widget labels */
    div[data-testid="stWidgetLabel"],
    div[data-testid="stWidgetLabel"] > div,
    div[data-testid="stWidgetLabel"] p {
        width: 100% !important;
        font-family: "Lato", sans-serif !important;
        color: #145A32 !important;
        font-size: 34px !important;
        font-weight: 900 !important;
        text-align: center !important;
        justify-content: center !important;
        margin-bottom: 4px !important;
    }

    div[data-testid="stNumberInput"] label p {
        color: #145A32 !important;
        font-family: "Lato", sans-serif !important;
        font-size: 24px !important;
        font-weight: 900 !important;
        text-align: center !important;
        white-space: nowrap !important;
    }

    /* Category segmented control alignment */
    div[data-testid="stSegmentedControl"] {
        width: 100%;
        margin: 0 auto 20px auto;
        text-align: center;
    }
    div[data-testid="stSegmentedControl"] label,
    div[data-testid="stSegmentedControl"] label > div {
        width: 100% !important;
        justify-content: center !important;
        text-align: center !important;
    }
    div[data-testid="stSegmentedControl"] [role="radiogroup"] {
        justify-content: center;
    }

    /* Number inputs */
    div[data-testid="stNumberInput"] {
        max-width: 320px;
        width: 320px;
        margin: 0 auto 14px auto;
        text-align: center;
    }
    div[data-testid="stNumberInput"] label,
    div[data-testid="stNumberInput"] label > div {
        width: 100% !important;
        justify-content: center !important;
        text-align: center !important;
    }
    div[data-testid="stNumberInput"] input {
        min-height: 42px;
        font-size: 18px;
        font-weight: 600;
    }
    button[data-testid="stNumberInputStepUp"],
    button[data-testid="stNumberInputStepDown"] {
        display: none;
    }

    /* Predict button */
    div[data-testid="stButton"] > button {
        background-color: #198754;
        color: white;
        border: 1px solid #198754;
        min-height: 72px;
        font-size: 30px;
        font-weight: 900;
        font-family: "Lato", sans-serif;
        margin-top: 64px;
    }
    div[data-testid="stButton"] > button:hover {
        background-color: #157347;
        border-color: #146c43;
        color: white;
    }
    .prediction-section,
    [data-testid="stMetric"],
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] {
        text-align: center;
        justify-content: center;
        display: flex;
    }
    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricValue"] {
        font-weight: 900;
        text-align: center;
    }
    [data-testid="stMetricDelta"] {
    justify-content: center;
    width: 100%;
    margin-top: 8px;
    position: relative;
    left: 0px;
    }
    
    [data-testid="stCaptionContainer"] {
        white-space: nowrap;
        text-align: center;
        width: 100%;
        margin: -50px !important;
        justify-content: center;
    }
    .prediction-section h2 {
        text-align: center;
        white-space: nowrap;
        width: 100%;
        margin-left: auto;
        margin-right: auto;
    }
    .section-title {
        text-align: center;
        white-space: nowrap;
    }
    .category-label {
        width: 100%;
        text-align: center;
        padding-right: 30px;
        font-family: "Lato", sans-serif;
        color: #145A32;
        font-size: 50px;
        font-weight: 900;
        margin-bottom: 4px;
    }
    [data-testid="stAlert"],
    [data-testid="stAlert"] > div {
        text-align: center;
        justify-content: center;
        margin-left: auto;
        margin-right: auto;
    }
    .outlook-section {
        max-width: 760px;
        margin: 24px auto 0 auto;
        text-align: center;
    }

    h2.outlook-title {
    font-size: 25px !important;
    font-family: "Lato", sans-serif !important;
    font-weight: 650 !important;
    text-align: center !important;
    margin-bottom: 10px !important;
    white-space: nowrap;
    }
    .outlook-description {
        max-width: 680px;
        margin: 0 auto;
        padding: 16px 20px;
        border-radius: 10px;
        background-color: #EEF0F2;
        color: #31333F;
        text-align: center;
    }
    .signal-card-row {
        display: none;
    }
    .signal-card {
        width: 50%;
        min-height: 90px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        padding: 12px 16px;
        text-align: center;
        background: #FFFFFF;
    }
    .signal-card:first-child {
        border-right: 2px solid #145A32;
    }
    .signal-card-title {
        font-size: 15px;
        font-weight: 800;
        color: #31333F;
        margin-bottom: 6px;
    }
    .signal-card-value {
        font-size: 24px;
        font-weight: 900;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Last-Minute Ticket Price Prediction")
st.markdown(
    '<p class="subtitle">+ Buy/Wait Recommendation Engine</p>',
    unsafe_allow_html=True,
)

left, center, right = st.columns([1.1, 2, 0.9])

with center:
    st.markdown(
        '<p class="category-label" style="font-size: 20px;">Select a Category:</p>',
        unsafe_allow_html=True,
    )
    category = st.segmented_control(
        "Category",
        options=["Comedy", "Music", "Sports", "Theater"],
        default="Comedy",
        label_visibility="collapsed",
    )

ticket_price_today = st.number_input(
    "Ticket Price Today ($)",
    min_value=0.0,
    value=0.0,
    step=1.0,
    key="ticket_price_today",
)

days_until_event = st.number_input(
    "Days Until Event",
    min_value=0,
    value=7,
    step=1,
)


@st.cache_resource
def load_model():
    project_root = Path(__file__).resolve().parent.parent
    model_path = project_root / "navya_files" / "models" / "price_model.joblib"
    if not model_path.exists():
        raise FileNotFoundError(f"Prediction model not found: {model_path}")

    model_bundle = joblib.load(model_path)
    if not isinstance(model_bundle, dict) or "model" not in model_bundle:
        raise ValueError("The prediction model bundle is missing the 'model' entry.")
    if "features" not in model_bundle:
        raise ValueError("The prediction model bundle is missing the 'features' entry.")
    return model_bundle


left_button_column, button_column, right_button_column = st.columns([1, 1.2, 1])
with button_column:
    predict_clicked = st.button(
        "Predict Ticket Price",
        use_container_width=True,
        key="predict_ticket_price",
    )

    
if predict_clicked:
    try:
        model_bundle = load_model()
        model = model_bundle["model"]
        feature_names = list(model_bundle["features"])
    except (FileNotFoundError, ValueError, OSError) as error:
        st.error(str(error))
        st.stop()

    # The navya model was trained on the engineered feature schema below.
    # Fill context fields that are not exposed by this app with neutral
    # defaults; inputs that are exposed in the UI come directly from users.
    tomorrow = date.today() + timedelta(days=1)
    input_data = pd.DataFrame(0.0, index=[0], columns=feature_names)
    input_data.loc[0, "days_before_event"] = max(0, days_until_event - 1)
    input_data.loc[0, "log_price"] = math.log1p(ticket_price_today)
    input_data.loc[0, "days_tracked"] = 1.0
    input_data.loc[0, "log_venue_size"] = math.log1p(10000.0)
    input_data.loc[0, "event_weekday"] = tomorrow.weekday()
    input_data.loc[0, "weekend_event"] = int(tomorrow.weekday() >= 5)
    input_data.loc[0, "event_month"] = tomorrow.month

    region_columns = ["region_northeast", "region_south", "region_west"]
    for column in region_columns:
        if column in input_data.columns:
            input_data.loc[0, column] = 0.0

    category_column = f"cat_{category}"
    if category_column in input_data.columns:
        input_data.loc[0, category_column] = 1.0

    # Venue type is not collected by this UI, so use the neutral/other bucket.
    if "vt_other" in input_data.columns:
        input_data.loc[0, "vt_other"] = 1.0

    model_output = model.predict(input_data)
    raw_output = float(model_output[0])

    # The navya model predicts tomorrow's percentage change as a decimal.
    prediction = ticket_price_today * (1.0 + raw_output)

    prediction = max(0.0, prediction)

    price_change = prediction - ticket_price_today

    if ticket_price_today > 0:
        price_change_pct = (price_change / ticket_price_today) * 100
    else:
        price_change_pct = 0

    st.divider()
    left_prediction, prediction_center, right_prediction = st.columns([1, 2, 1])

    with prediction_center:
        st.markdown(
            '<div class="prediction-section">'
            '<h2>Your Ticket Price Prediction</h2>'
            '</div>',
            unsafe_allow_html=True,
        )

        st.metric(
            "Predicted Price Tomorrow:",
            f"${prediction:,.2f}",
            delta=f"${price_change:+,.2f}",
        )

        st.caption(
            f"Tomorrow's predicted ticket price for a {category} event "
            f"currently {days_until_event} days away."
        )

    # --------------------------------
    # Historical price summary table
    # --------------------------------

    st.divider()
    st.markdown(
        f'<h2 class="section-title">Typical {category} Price Trends</h2>',
        unsafe_allow_html=True,
    )

    project_root = Path(__file__).resolve().parent
    historical_df = pd.read_csv(project_root / "all_data" / "all_events.csv")

    recommendation = "INSUFFICIENT DATA"

    category_history = historical_df[
        historical_df["category"] == category
    ].copy()

    if not category_history.empty:
        event_averages = (
            category_history
            .groupby(["event_id", "days_before_event"], as_index=False)
            ["lowest_price_usd"]
            .mean()
        )

        trend = (
            event_averages
            .groupby("days_before_event", as_index=False)
            .agg(average_price=("lowest_price_usd", "mean"))
            .sort_values("days_before_event", ascending=False)
        )

        # Show every historical day from the user's input through 1 day before
        summary_rows = []

        for days_left in range(days_until_event, 0, -1):
            current = trend[
                trend["days_before_event"] == days_left
            ]

            if current.empty:
                continue

            current_price = float(current.iloc[0]["average_price"])
            previous = trend[
                trend["days_before_event"] == days_left + 1
            ]

            change = None
            if not previous.empty:
                previous_price = float(previous.iloc[0]["average_price"])
                change = current_price - previous_price

            summary_rows.append({
                "Days Before Event": days_left,
                "Historical Average": f"${current_price:,.2f}",
                "Price Change": change,
            })

        if summary_rows:
            summary_df = pd.DataFrame(summary_rows)
            styled_summary = (
                summary_df.style
                .format({
                    "Price Change": lambda value: (
                        "N/A" if pd.isna(value) else f"${value:+,.2f}"
                    )
                })
                .map(
                    lambda value: (
                        "color: #198754; font-weight: 700"
                        if pd.notna(value) and value > 0
                        else (
                            "color: #D32F2F; font-weight: 700"
                            if pd.notna(value) and value < 0
                            else ""
                        )
                    ),
                    subset=["Price Change"],
                )
            )

            table_left, table_center, table_right = st.columns([1, 4, 1])
            with table_center:
                st.dataframe(
                    styled_summary,
                    hide_index=True,
                    use_container_width=True,
                )
        else:
            st.info(
                f"No historical summary is available from "
                f"{days_until_event} days through "
                "1 day before the event."
            )

        # --------------------------------
        # Buy / Wait Recommendation Logic
        # --------------------------------

        # Get historical average price change
        current_day = trend[
            trend["days_before_event"] == days_until_event
        ]

        next_day = trend[
            trend["days_before_event"] == days_until_event + 1
        ]

        historical_change = None

        if not current_day.empty and not next_day.empty:
            current_avg = float(current_day.iloc[0]["average_price"])
            next_avg = float(next_day.iloc[0]["average_price"])

            # Positive means prices historically increase
            # as the event gets closer
            historical_change = current_avg - next_avg

        # Determine ML signal
        if price_change_pct > 2:
            ml_signal = "BUY"
        elif price_change_pct < -2:
            ml_signal = "WAIT"
        else:
            ml_signal = "NEUTRAL"

        # Determine historical signal
        if historical_change is None:
            historical_signal = "UNAVAILABLE"
        elif historical_change > 0:
            historical_signal = "BUY"
        elif historical_change < 0:
            historical_signal = "WAIT"
        else:
            historical_signal = "NEUTRAL"

        # Combine signals
        if historical_signal == "UNAVAILABLE":
            recommendation = "INSUFFICIENT DATA"

        elif ml_signal == historical_signal and ml_signal != "NEUTRAL":
            recommendation = ml_signal

        else:
            recommendation = "NEUTRAL"

        # Display recommendation
        st.divider()
        ml_direction = "Increasing" if price_change > 0 else (
            "Decreasing" if price_change < 0 else "No Change"
        )

        if historical_change is None:
            historical_direction = "Unavailable"
            historical_color = "#31333F"
        elif historical_change > 0:
            historical_direction = "Increasing"
            historical_color = "#198754"
        elif historical_change < 0:
            historical_direction = "Decreasing"
            historical_color = "#D32F2F"
        else:
            historical_direction = "No Change"
            historical_color = "#31333F"

        ml_color = (
            "#198754" if ml_direction == "Increasing"
            else "#D32F2F" if ml_direction == "Decreasing"
            else "#31333F"
        )

        st.markdown(
            '<h2 class="section-title">Buy / Wait Recommendation:</h2>',
            unsafe_allow_html=True,
        )

        if recommendation == "BUY":
            st.success(f"Recommendation: {recommendation}")
        elif recommendation == "WAIT":
            st.warning(f"Recommendation: {recommendation}")
        else:
            st.info(f"Recommendation: {recommendation}")

    else:
        st.warning(f"No historical data found for {category} events.")

    if recommendation == "BUY":
        summary = (
            f"The model suggests buying now rather than waiting. "
            f"Ticket prices are predicted to change from "
            f"${ticket_price_today:.2f} today to ${prediction:.2f} tomorrow, "
            f"and historical trends support purchasing sooner."
        )

    elif recommendation == "WAIT":
        summary = (
            f"The model suggests waiting before purchasing. "
            f"Ticket prices are predicted to decrease from "
            f"${ticket_price_today:.2f} today to ${prediction:.2f} tomorrow, "
            f"which may make tickets less expensive."
        )

    elif recommendation == "NEUTRAL":
        summary = (
            "There isn't a strong indication to buy or wait right now. "
            "The model prediction and historical price trends do not "
            "strongly favor either buying now or waiting."
        )

    else:
        summary = (
            "There isn't enough historical information to make a reliable "
            "buy-or-wait recommendation. Consider monitoring ticket prices "
            "before making a purchase."
        )

    st.markdown(
        '<div class="outlook-section">'
        '<h2 class="outlook-title">Your Ticket Price Outlook</h2>'
        f'<div class="outlook-description">{summary}</div>'
        '</div>',
        unsafe_allow_html=True,
    )

