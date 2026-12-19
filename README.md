# OpenSupply 📦
### Open-source supply chain intelligence platform

OpenSupply is a lightweight analytics application that helps teams explore demand, understand inventory risk, generate replenishment suggestions and monitor supplier performance.

Built with Python, Streamlit, Pandas, Statsmodels and Plotly.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Community%20project-informational)

## Features

- **Supply chain control tower:** headline KPIs, demand trends and inventory health.
- **Demand forecasting:** Moving Average, Exponential Smoothing and Holt-Winters methods.
- **Forecast evaluation:** simple rolling backtest with MAPE where sufficient history exists.
- **Inventory optimisation:** estimated safety stock, reorder point and suggested order quantity.
- **Supplier scorecards:** weighted delivery, quality and cost competitiveness score.
- **Data manager:** upload CSV files and validate their required columns.
- **Exports:** download forecast, replenishment and supplier scorecard CSV files.

## Quick start

### 1. Requirements

- Python 3.10 or newer
- pip

### 2. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/opensupply.git
cd opensupply
```

### 3. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Launch OpenSupply

```bash
streamlit run app.py
```

Streamlit will print a local URL, normally `http://localhost:8501`. Open it in your browser.

The repository includes sample data in `data/`, so the app is ready to explore after installation.

## Repository structure

```text
opensupply/
├── app.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── data/
│   ├── sales.csv
│   ├── inventory.csv
│   └── suppliers.csv
├── modules/
│   ├── __init__.py
│   ├── analytics.py
│   ├── data_manager.py
│   ├── forecasting.py
│   ├── inventory.py
│   └── supplier.py
└── tests/
    ├── __init__.py
    └── test_core.py
```

## Bring your own data

Use the **Data Manager** page to upload CSV files for the current session, or replace the sample files under `data/` to make your own data the default.

### `sales.csv`

| Column | Description |
|---|---|
| `date` | Transaction or demand date, parseable as a date |
| `sku` | Product identifier |
| `quantity` | Units sold or consumed; non-negative number |

### `inventory.csv`

| Column | Description |
|---|---|
| `sku` | Product identifier matching sales data |
| `product` | Product name |
| `on_hand` | Current available stock |
| `lead_time_days` | Supplier replenishment lead time in days |
| `unit_cost` | Unit acquisition cost |
| `supplier` | Supplier name (optional for calculations) |
| `category` | Product category (optional) |

### `suppliers.csv`

| Column | Description |
|---|---|
| `supplier` | Supplier name |
| `on_time_pct` | On-time delivery percentage (0–100) |
| `quality_pct` | Accepted/quality performance percentage (0–100) |
| `cost_index` | Relative cost index; 100 is the benchmark |
| `orders` | Number of orders (optional) |

## Methodology and assumptions

### Forecasting
- Demand is aggregated into monthly buckets.
- Moving Average uses up to the latest three observations.
- Exponential Smoothing and Holt-Winters use Statsmodels.
- Holt-Winters attempts additive seasonality when at least 24 monthly observations are available and falls back to simple exponential smoothing if fitting fails.
- The displayed MAPE is a small rolling-origin backtest, not a guarantee of forecast accuracy.

### Inventory
- Safety stock uses a normal approximation and a selectable service-level z-score.
- Reorder point = average daily demand × lead time + safety stock.
- Suggested order quantity is the positive difference between reorder point and on-hand stock.
- The current starter version does not yet model MOQ, pack-size rounding, open purchase orders, review periods or multi-echelon inventory.

### Supplier score
- On-time delivery: 40%
- Quality: 40%
- Cost competitiveness: 20%

The cost index is relative: 100 is the benchmark, lower values indicate more competitive cost. Adjust weights and definitions to match your organisation's procurement policy.

## Run tests

```bash
pytest -q
```

## Roadmap

- [ ] Add reorder quantities with MOQ and pack-size constraints.
- [ ] Add purchase order and inbound shipment tracking.
- [ ] Add ABC/XYZ segmentation.
- [ ] Add forecast model comparison and richer backtesting.
- [ ] Add database support and user authentication.
- [ ] Add scenario planning and what-if simulations.
- [ ] Add optional LLM-based explanations with transparent, user-configured providers.

## Contributing

Contributions, bug reports and feature requests are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Add or update tests.
4. Open a pull request describing the change.

Please do not commit confidential company, supplier or customer data.

## Disclaimer

OpenSupply is an educational and operational decision-support project. Forecasts and inventory parameters are estimates based on the data and assumptions supplied by the user. Validate outputs before making purchasing, service-level or financial decisions.

## License

Released under the [MIT License](LICENSE).
