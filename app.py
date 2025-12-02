# app.py
import os

from dash import Dash
import dash_bootstrap_components as dbc

from layout import create_layout
from callbacks import register_callbacks

# Create Dash app
app = Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    assets_folder="image",  # folder where logo.png lives
)

# Expose the underlying Flask server for Gunicorn/Fly.io
server = app.server

app.title = "openFDA Safety Explorer"

# Layout & callbacks
app.layout = create_layout(app)
register_callbacks(app)

if __name__ == "__main__":
    # For local development; Fly/Gunicorn will ignore this block
    port = int(os.environ.get("PORT", 8050))
    app.run_server(
        debug=True,          # you can change to False in production if you want
        host="0.0.0.0",
        port=port,
    )
