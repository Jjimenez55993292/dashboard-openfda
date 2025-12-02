# callbacks.py
from datetime import datetime

from dash import Input, Output, State
import plotly.express as px

from config import MAX_SAMPLE_ROWS
from openfda_client import (
    build_date_search,
    add_optional_filters,
    fetch_sample_reports,
    fetch_time_series,
)


def register_callbacks(app):
    @app.callback(
        [
            Output("total-reports", "children"),
            Output("unique-drugs", "children"),
            Output("top-reaction", "children"),
            Output("events-over-time", "figure"),
            Output("top-reactions", "figure"),
            Output("reports-table", "data"),
            Output("status-text", "children"),
        ],
        Input("run-query", "n_clicks"),
        State("lookback-dropdown", "value"),
        State("year-dropdown", "value"),
        State("drug-input", "value"),
        State("reaction-input", "value"),
        prevent_initial_call=True,
    )
    def update_dashboard(n_clicks, lookback_days, year_value, drug_value, reaction_value):
        # Normalize year
        year = None if (year_value in (-1, None)) else int(year_value)

        # 1. Build search string + date range
        search_core, start_date, end_date = build_date_search(lookback_days, year)
        drug_value_norm = (drug_value or "").strip() or None
        reaction_value_norm = (reaction_value or "").strip() or None
        search = add_optional_filters(search_core, drug_value_norm, reaction_value_norm)

        # Expected days for time-series resolution
        expected_days = (end_date - start_date).days + 1

        # 2. Fetch sample reports (for cards + table)
        sample_df, total_reports, sample_err = fetch_sample_reports(
            search, limit=min(MAX_SAMPLE_ROWS, 100)
        )

        # 3. Fetch time series (for Events over time chart)
        ts_df, ts_err = fetch_time_series(search, expected_days)

        # ----- Handle no data -----
        if (sample_df is None or sample_df.empty) and (ts_df is None or ts_df.empty):
            empty_fig = px.line(title="No results. Try broadening your filters.")
            empty_bar = px.bar(title="No results.")
            status = sample_err or ts_err or "No data returned for this combination of filters."
            return "0", "0", "--", empty_fig, empty_bar, [], status

        # ----------------- KPI cards (sample) -----------------
        if sample_df is None or sample_df.empty:
            unique_drugs = 0
            top_reaction = "--"
            table_data = []
        else:
            unique_drugs = (
                sample_df["drug_names"]
                .dropna()
                .str.split(",")
                .explode()
                .str.strip()
                .nunique()
            )

            reaction_counts = (
                sample_df["reactions"]
                .dropna()
                .str.split(",")
                .explode()
                .str.strip()
                .value_counts()
            )
            top_reaction = (
                reaction_counts.index[0] if not reaction_counts.empty else "--"
            )

            table_df = sample_df.copy()
            table_df["receivedate"] = table_df["receivedate"].dt.strftime("%Y-%m-%d")
            table_df = table_df.sort_values("receivedate", ascending=False).head(100)
            table_data = table_df.to_dict("records")

        # ----------------- Events over time -----------------
        if ts_df is not None and not ts_df.empty:
            mask = (
                (ts_df["date"].dt.date >= start_date)
                & (ts_df["date"].dt.date <= end_date)
            )
            ts_df = ts_df[mask]
            events_fig = px.line(ts_df, x="date", y="count", markers=True)
            events_fig.update_layout(
                xaxis_title="Receive date",
                yaxis_title="Reports",
                template="plotly_white",
                margin=dict(l=40, r=20, t=40, b=40),
            )
        else:
            events_fig = px.line(title="No results. Try broadening your filters.")
            events_fig.update_layout(template="plotly_white")

        # ----------------- Top reactions bar (sample) -----------------
        if sample_df is not None and not sample_df.empty:
            rx_counts = (
                sample_df["reactions"]
                .dropna()
                .str.split(",")
                .explode()
                .str.strip()
                .value_counts()
                .head(10)
                .reset_index()
            )
            rx_counts.columns = ["reaction", "reports"]
            rx_fig = px.bar(
                rx_counts,
                x="reports",
                y="reaction",
                orientation="h",
            )
            rx_fig.update_layout(
                xaxis_title="Reports",
                yaxis_title="Reaction",
                template="plotly_white",
                margin=dict(l=120, r=20, t=40, b=40),
            )
        else:
            rx_fig = px.bar(title="No reactions in sample.")
            rx_fig.update_layout(template="plotly_white")

        # ----------------- Status text -----------------
        status_parts = []
        if total_reports:
            status_parts.append(f"API total: {total_reports:,}")
        else:
            status_parts.append("API total: unknown")

        if year:
            status_parts.append(f"Year: {year}")
        else:
            status_parts.append(f"Lookback: last {lookback_days} days")

        status_parts.append(
            "Query time: {0}".format(
                datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
            )
        )
        status = " · ".join(status_parts)

        return (
            f"{total_reports:,}",
            f"{unique_drugs:,}",
            top_reaction,
            events_fig,
            rx_fig,
            table_data,
            status,
        )
