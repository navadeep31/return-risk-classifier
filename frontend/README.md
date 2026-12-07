# Order Risk Intelligence – Frontend

A six-page, responsive frontend built specifically for the uploaded `project.zip` source. It uses the uploaded Galindo font and an AdFlux-inspired light lavender / violet visual system.

## Important: what this frontend targets
The uploaded project is titled **E-Commerce Order Cancellation & Return Risk Intelligence System**. Its `backend.py` is a FastAPI Random Forest classifier with:
- `GET /health`
- `GET /`
- `POST /predict`

The backend does **not** implement retail customer CRUD, transaction listing, K-Means segmentation, or the six analytics endpoints proposed in the earlier Retail Intelligence brief. This frontend therefore does not invent those API routes or pretend those functions are available.

## Pages
1. **Overview** (`index.html`) – source dataset metrics, monthly revenue, top countries, order-hour chart and the notebook's risk-class distribution.
2. **Risk assessment** (`assessment.html`) – form with the exact five inputs accepted by `backend.py`; submits to `POST /predict` and renders the actual API response.
3. **Prediction history** (`history.html`) – locally stores successful API responses in this browser's `localStorage`. This is not server-side persistence.
4. **Dataset insights** (`dataset.html`) – product/country charts and cancellation statistics derived from the uploaded `online_retail.csv`.
5. **Model insights** (`model.html`) – Random Forest description, model inputs, class labels, workflow and source-file caveats.
6. **API settings** (`settings.html`) – configure API base URL and test `GET /health`.

## Technology
- HTML5 / CSS3 / vanilla JavaScript ES modules
- Fetch API for backend communication
- Chart.js via CDN
- Galindo Regular font bundled locally (`assets/fonts/Galindo-Regular.ttf`)
- No frontend framework and no second backend

## Run locally
Run a static web server from this folder (ES modules do not run reliably from `file://`):

```bash
python -m http.server 5500
```

Open `http://localhost:5500`.

## Run the FastAPI backend
From the uploaded project root (the folder containing `backend.py`, `order_risk_model.pkl`, and `features.pkl`):

```bash
pip install -r requirements.txt
uvicorn backend:app --reload --port 8000
```

The frontend defaults to `http://localhost:8000`. Change the URL in **API settings** if you use another host or your ngrok public URL.

## CORS requirement
The supplied `backend.py` does not currently configure CORS. Because the frontend is served from port 5500, add CORS middleware to `backend.py` before creating the routes:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

For a temporary ngrok deployment, explicitly allow the frontend origin you are serving from. Avoid `*` for credentialed production deployments.

## Exact prediction request
The frontend sends:

```json
{
  "total_amount": 150.0,
  "total_items": 3,
  "is_guest": 0,
  "is_international": 1,
  "order_hour": 14
}
```

The backend calculates `average_price` internally and responds with `risk_code`, `risk_level`, `recommended_action`, and `computed_average_price`. The frontend displays those response fields without generating its own prediction.

## Data snapshot
`data/project-summary.json` is a compact aggregate snapshot computed from the uploaded `online_retail.csv` using the cleaning steps in `order_risk_classification_m.ipynb`. It avoids loading all 541,909 raw rows into the browser. It includes:
- Raw row count, cleaned sales lines, grouped invoice count and registered customer count
- Revenue and average unit price
- Monthly revenue, top countries, top products and order-hour aggregates
- Cancellation row/invoice counts

The dashboard's local data charts are not live API analytics. They are labelled as a snapshot from the supplied CSV.

## Important model caveats found in the uploaded source
- Notebook cell 7 creates `risk_score` from hand-set feature thresholds plus random noise, then maps it into three classes. The training target is therefore a synthetic proxy label, not an observed historical cancellation/return outcome.
- The notebook reports base Random Forest test accuracy of 90.28% and macro F1 of 0.8712; tuned test accuracy is 90.34%. The README instead reports approximately 86.4% accuracy and 0.83 macro F1. The notebook saves the tuned model but does not print its macro F1. The frontend flags this discrepancy rather than presenting one unsupported headline metric.
- Risk classes and recommended actions are displayed using the mapping defined in `backend.py`.

## Files
```text
order-risk-frontend/
├── index.html
├── assessment.html
├── history.html
├── dataset.html
├── model.html
├── settings.html
├── css/style.css
├── js/
│   ├── config.js
│   ├── api.js
│   ├── shared.js
│   ├── dashboard.js
│   ├── assessment.js
│   ├── history.js
│   ├── dataset.js
│   ├── model.js
│   └── settings.js
├── data/project-summary.json
└── assets/fonts/
    ├── Galindo-Regular.ttf
    └── OFL.txt
```
