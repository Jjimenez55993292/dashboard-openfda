# openFDA Safety Explorer

Modern dashboard for exploring FDA drug adverse event reports using the
[openFDA](https://open.fda.gov/apis/drug/event/) API.

This project is a Plotly Dash web app that lets you interactively explore adverse
event reports by time, year, drug name, and reported reactions.

> **Live demo:** [https://dashboard-openfda.fly.dev/](https://dashboard-openfda.fly.dev/)  
> **Repo root:** `DashBoard-openFDA/`  
> **Main app:** `app.py`  
> **Logo:** `image/logo.png`  
> **Screenshot:** `dashboard.png`

---

## Overview

![openFDA Safety Explorer dashboard](image/dashboard.png)

The dashboard lets you:

- Filter on recent time windows or full calendar years.
- Narrow results to a specific drug name or reaction term.
- See how many events were reported over time.
- Inspect the most frequent reactions and a sample of individual reports.

---

## Features

- **Interactive filters**

  - Lookback window (e.g., last 365 days)
  - Optional **Year** filter (uses the full calendar year, ignores lookback)
  - Filter by **Drug name contains**
  - Filter by **Reaction contains**

- **Key metrics**

  - Total number of reports returned by the query
  - Count of unique drugs (sampled from the returned events)
  - Top reaction term (sample)

- **Visualizations**

  - **Events over time** – line chart of number of reports by `receivedate`
  - **Top reactions** – bar chart for the most common reaction terms
  - **Sample of individual reports** – table with up to 100 rows

- **Branding**
  - Custom logo in the top-left: `image/logo.png`
  - Clean, modern layout suitable for use in a portfolio

---

## Tech Stack

- **Language:** Python 3.10+
- **Web framework:** [Dash](https://dash.plotly.com/)
- **Visualization:** [Plotly](https://plotly.com/python/)
- **Data handling:** `pandas`
- **HTTP client:** `requests`
- **Environment:** Works with virtualenv / venv, tested on Windows with Git Bash / PowerShell

---

## Project Structure

Recommended structure (what a hiring manager expects to see):

```text
DashBoard-openFDA/
├── app.py                   # Main Dash application
├── requirements.txt         # Python dependencies
├── dashboard.png            # Screenshot of the running dashboard
├── README.md                # Project documentation (this file)
├── image/
│   └── logo.png             # App logo shown in the header
├── assets/
│   └── styles.css           # (Optional) Custom CSS for Dash
└── scripts/
    └── run_dashboard.sh     # Bash helper script for setup & run
```
