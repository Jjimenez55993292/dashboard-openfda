# layout.py
from dash import dcc, html, dash_table
import dash_bootstrap_components as dbc

from config import DEFAULT_DAYS, LOOKBACK_OPTIONS, get_year_options


def create_layout(app):
    """
    Build and return the full Dash layout.
    `app` is needed only so we can call app.get_asset_url("logo.png").
    """
    year_options = get_year_options()

    return dbc.Container(
        [
            # ----------------- Header -----------------
            dbc.Row(
                [
                    dbc.Col(
                        html.Img(
                            src=app.get_asset_url("logo.png"),
                            style={
                                "height": "60px",
                                "marginRight": "16px",
                            },
                        ),
                        width="auto",
                    ),
                    dbc.Col(
                        [
                            html.H2("openFDA Safety Explorer", className="mb-1"),
                            html.P(
                                "Modern dashboard for exploring FDA drug adverse event reports",
                                className="text-muted mb-0",
                            ),
                        ]
                    ),
                ],
                align="center",
                className="mt-3 mb-4",
            ),

            # ----------------- Body -----------------
            dbc.Row(
                [
                    # -------- Filters column --------
                    dbc.Col(
                        [
                            html.H5("Filters"),

                            dbc.Label("Lookback window"),
                            dcc.Dropdown(
                                id="lookback-dropdown",
                                options=LOOKBACK_OPTIONS,
                                value=DEFAULT_DAYS,
                                clearable=False,
                            ),
                            html.Br(),

                            dbc.Label("Year (optional)"),
                            dcc.Dropdown(
                                id="year-dropdown",
                                options=year_options,
                                value=2023,
                                clearable=False,
                            ),
                            html.Small(
                                "If a year is selected, the full calendar year is used "
                                "and the lookback window is ignored.",
                                className="text-muted",
                            ),
                            html.Hr(),

                            dbc.Label("Drug name contains"),
                            dbc.Input(
                                id="drug-input",
                                type="text",
                                placeholder="e.g. ibuprofen",
                                debounce=True,
                            ),
                            html.Small(
                                "Matches medicinal product name in reports.",
                                className="text-muted",
                            ),
                            html.Hr(),

                            dbc.Label("Reaction contains"),
                            dbc.Input(
                                id="reaction-input",
                                type="text",
                                placeholder="e.g. headache",
                                debounce=True,
                            ),
                            html.Small(
                                "Matches MedDRA reaction term.",
                                className="text-muted",
                            ),
                            html.Hr(),

                            dbc.Button(
                                "Run query",
                                id="run-query",
                                color="primary",
                                className="w-100",
                            ),
                            html.Br(),
                            html.Br(),
                            html.Div(id="status-text", className="small text-muted"),
                            html.Br(),
                            html.Div(
                                [
                                    html.Small("Data source: "),
                                    html.A(
                                        "openFDA drug adverse events API",
                                        href="https://open.fda.gov/apis/drug/event/",
                                        target="_blank",
                                    ),
                                ],
                                className="text-muted",
                            ),
                        ],
                        width=3,
                    ),

                    # -------- Main content column --------
                    dbc.Col(
                        [
                            # KPI cards
                            dbc.Row(
                                [
                                    dbc.Col(
                                        dbc.Card(
                                            [
                                                dbc.CardHeader("Total reports"),
                                                dbc.CardBody(
                                                    html.H3(
                                                        id="total-reports",
                                                        className="card-text",
                                                    )
                                                ),
                                            ]
                                        ),
                                        md=4,
                                    ),
                                    dbc.Col(
                                        dbc.Card(
                                            [
                                                dbc.CardHeader("Unique drugs (sample)"),
                                                dbc.CardBody(
                                                    html.H3(
                                                        id="unique-drugs",
                                                        className="card-text",
                                                    )
                                                ),
                                            ]
                                        ),
                                        md=4,
                                    ),
                                    dbc.Col(
                                        dbc.Card(
                                            [
                                                dbc.CardHeader("Top reaction (sample)"),
                                                dbc.CardBody(
                                                    html.H5(
                                                        id="top-reaction",
                                                        className="card-text",
                                                    )
                                                ),
                                            ]
                                        ),
                                        md=4,
                                    ),
                                ],
                                className="mb-4",
                            ),

                            # Charts
                            dbc.Row(
                                [
                                    dbc.Col(
                                        dbc.Card(
                                            [
                                                dbc.CardHeader("Events over time"),
                                                dbc.CardBody(
                                                    dcc.Graph(id="events-over-time")
                                                ),
                                            ]
                                        ),
                                        md=6,
                                    ),
                                    dbc.Col(
                                        dbc.Card(
                                            [
                                                dbc.CardHeader("Top reactions (sample)"),
                                                dbc.CardBody(
                                                    dcc.Graph(id="top-reactions")
                                                ),
                                            ]
                                        ),
                                        md=6,
                                    ),
                                ],
                                className="mb-4",
                            ),

                            # Table
                            dbc.Card(
                                [
                                    dbc.CardHeader(
                                        "Sample of individual reports (max 100)"
                                    ),
                                    dbc.CardBody(
                                        dash_table.DataTable(
                                            id="reports-table",
                                            columns=[
                                                {
                                                    "name": "Receive date",
                                                    "id": "receivedate",
                                                },
                                                {"name": "Drugs", "id": "drug_names"},
                                                {
                                                    "name": "Reactions",
                                                    "id": "reactions",
                                                },
                                                {"name": "Serious", "id": "serious"},
                                                {"name": "Country", "id": "country"},
                                            ],
                                            page_size=10,
                                            style_table={"overflowX": "auto"},
                                            style_cell={
                                                "textAlign": "left",
                                                "fontSize": 12,
                                            },
                                        )
                                    ),
                                ]
                            ),
                        ],
                        width=9,
                    ),
                ]
            ),
        ],
        fluid=True,
    )
