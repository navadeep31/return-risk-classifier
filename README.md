# E-Commerce Order Cancellation & Return Risk Intelligence System

This bundle contains the supplied project files, a corrected FastAPI backend, and the matching six-page frontend.

## Quick start (Windows)

1. Extract this ZIP to a normal folder (for example, `C:\Users\praje\Downloads\order-risk-intelligence-complete`).
2. Open Command Prompt in that extracted folder and install dependencies:

   ```cmd
   python -m pip install -r requirements.txt
   ```

3. Double-click `START_PROJECT.bat`. It opens separate backend and frontend terminal windows and opens the dashboard in your browser.
4. Keep both terminal windows open. The dashboard is at `http://127.0.0.1:5500`.
5. In the dashboard, open **API Settings** and test the connection. The default API URL is `http://127.0.0.1:8000`.
6. Open **Risk Assessment** and submit an order to test the live model.

## Manual start (if the launcher does not work)

Backend terminal, in this folder (where `backend.py` lives):

```cmd
python -m uvicorn backend:app --reload --port 8000
```

Frontend terminal, in the `frontend` subfolder (where `index.html` lives):

```cmd
python -m http.server 5500
```

## API endpoints

- `GET /` — API welcome message
- `GET /health` — health check
- `POST /predict` — Random Forest prediction

The prediction request uses five inputs: `total_amount`, `total_items`, `is_guest`, `is_international`, and `order_hour`. The backend computes `average_price` as total amount divided by total items.

Example request:

```json
{
  "total_amount": 150.0,
  "total_items": 3,
  "is_guest": 0,
  "is_international": 1,
  "order_hour": 14
}
```

## What was fixed

- Added the missing `CORSMiddleware` import.
- Configured CORS for `http://localhost:5500` and `http://127.0.0.1:5500`.
- Resolved model and feature file paths relative to `backend.py`, so startup does not depend on the current working directory.
- Added request validation so `total_items` must be at least 1 and the order hour must be 0–23.
- Added `requirements.txt`, which was absent from the uploaded archive.
- Set the frontend's default API URL to `http://127.0.0.1:8000`.
- Added `START_PROJECT.bat` to launch both servers.

## Important model note

The supplied notebook generates the risk target from rule-based feature thresholds plus random noise. Treat the classifier output as a prediction of that project's constructed risk labels, not as a proven probability of a real-world cancellation or return.

## Folder layout

- `backend.py`, `order_risk_model.pkl`, `features.pkl` — API and trained model
- `frontend/` — dashboard website
- `order_risk_classification_m.ipynb`, CSV and supporting pickle files — supplied project materials
- `requirements.txt` — Python dependencies
- `START_PROJECT.bat` — Windows launcher

## Product, category and revenue-loss intelligence (added)

Existing `/predict`, the Random Forest model, its six features and all original pages are unchanged.

New pages: **Product risk** (searchable catalogue order builder, per-product risk and "why"), **Category risk**, **Returned value**.

New endpoints: `GET /products/search?q=`, `GET /products/risk`, `GET /products/{stock_code}`, `GET /categories/risk`,
`GET /revenue-loss`, `GET /model/return-metrics`, `POST /order/analyze`.

Data is built from the supplied CSVs only: `python build_risk_data.py` regenerates `risk_data/`.

Risk bands (proposed, not yet validated): Low 0-5%, Moderate >5-15%, High >15% return rate; fewer than 20 units sold = Insufficient Data.

Known limitations: categories are keyword-based and preliminary; estimated returned sales value = returned units x average price (not profit loss); the return-likelihood model is modest-signal and indicative; cancellation prediction is not built because cancellation invoices cannot be linked to their original orders in this dataset.

## Revised risk intelligence: interpretation and validation

The original model, features, `/predict` implementation, CSS, original pages and input CSVs remain unchanged. The historical product risk bands retain the supplied product summary's formula (recorded returned units / (sold + returned units)); this is a credit/return share, not a true return probability. The product summary is a subset and is not interchangeable with the full raw transaction history. Category assignments use word boundaries and object-type precedence; `risk_data/category_review.csv` records candidates and review status. No categories are externally verified. Food-themed merchandise is not automatically labelled edible food. The bands and minimum 20 units remain provisional.

The retrospective model uses raw positive sales and negative C-invoice lines, consistently parsed dates, pre-July 2011 inputs and July–December 2011 outcomes. Five-fold out-of-fold scores are displayed only for eligible products; these are uncalibrated ranking scores, not live probabilities. The dataset cannot distinguish actual returns from pre-dispatch cancellations or reliably link credits to original orders; no separate cancellation model is claimed. Estimated returned value is not profit loss. Order exposure is a historical proxy and coverage of rated order value is shown. Unknown product codes cause an explicit error rather than silently dropping order lines.

Validation in the development environment: data rebuild succeeded; all GET endpoints and both POST endpoints tested with FastAPI TestClient; invalid mixed order rejected; JavaScript syntax checks passed. The original model was saved with scikit-learn 1.9.1 according to its pickle metadata, while the test environment used 1.8.0 and emitted a compatibility warning. Predictions executed successfully, but matching the original training environment is recommended. Windows launcher and browser interactions have not been fully tested. Run START_PROJECT.bat and verify locally.
