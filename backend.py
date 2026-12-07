from pathlib import Path
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import joblib
import pandas as pd

# Resolve model files relative to this backend.py, so the server works
# regardless of the terminal's current working directory.
PROJECT_DIR = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_DIR / "order_risk_model.pkl"
FEATURES_PATH = PROJECT_DIR / "features.pkl"

app = FastAPI(title="Order Risk Classification API")

# Allow local development and the deployed frontend to call this API.
# On Render, set FRONTEND_ORIGINS to the exact Netlify URL, e.g.
# https://your-project-name.netlify.app
frontend_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("FRONTEND_ORIGINS", "").split(",")
    if origin.strip()
]
allowed_origins = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    *frontend_origins,
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the trained model and the exact feature order used during training.
model = joblib.load(MODEL_PATH)
features = joblib.load(FEATURES_PATH)


class Order(BaseModel):
    total_amount: float = Field(ge=0, description="Total cart price in GBP")
    total_items: int = Field(ge=1, description="Number of units in the order")
    is_guest: int = Field(ge=0, le=1, description="1 for guest checkout, 0 for registered")
    is_international: int = Field(ge=0, le=1, description="1 for international, 0 for UK domestic")
    order_hour: int = Field(ge=0, le=23, description="Hour of purchase, from 0 to 23")


@app.get("/")
def home():
    return {"message": "Order Risk Classification API is running successfully!"}


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model": "Order Risk Classifier",
        "version": "1.0.0",
        "message": "API is up and running!",
    }


@app.post("/predict")
def predict_risk(order: Order):
    # The frontend sends five fields; average_price is calculated here.
    calculated_avg_price = round(order.total_amount / order.total_items, 2)

    order_features = {
        "total_amount": order.total_amount,
        "total_items": order.total_items,
        "average_price": calculated_avg_price,
        "is_guest": order.is_guest,
        "is_international": order.is_international,
        "order_hour": order.order_hour,
    }

    input_df = pd.DataFrame([order_features])[features]
    pred_code = int(model.predict(input_df)[0])

    labels = {0: "Low Risk", 1: "Moderate Risk", 2: "High Risk"}
    actions = {
        0: "Auto-approve: Safe order for express dispatch.",
        1: "Standard Review: Verify order details before shipping.",
        2: "Hold Order: High cancellation risk, require customer confirmation.",
    }

    return {
        "risk_code": pred_code,
        "risk_level": labels[pred_code],
        "recommended_action": actions[pred_code],
        "computed_average_price": calculated_avg_price,
    }


# ---------------------------------------------------------------------------
# Product / category / revenue-loss intelligence (added; existing endpoints above are unchanged)
# ---------------------------------------------------------------------------
from typing import List, Optional
from fastapi import HTTPException, Query
import risk_engine


class OrderItem(BaseModel):
    stock_code: str
    quantity: int = Field(ge=1)


class OrderAnalysis(BaseModel):
    items: List[OrderItem] = Field(min_length=1)
    is_guest: int = Field(ge=0, le=1, default=0)
    is_international: int = Field(ge=0, le=1, default=0)
    order_hour: int = Field(ge=0, le=23, default=14)


@app.get("/products/search")
def products_search(q: str = Query(min_length=1), limit: int = Query(15, ge=1, le=50)):
    return {"results": risk_engine.search(q, limit)}


@app.get("/products/risk")
def products_risk(level: Optional[str] = None, category: Optional[str] = None,
                  sort: str = "ReturnedValue", limit: int = Query(100, ge=1, le=500)):
    return {"summary": risk_engine.summary(),
            "products": risk_engine.product_list(level, category, sort, limit)}


@app.get("/products/{stock_code}")
def product_detail(stock_code: str):
    p = risk_engine.get_product(stock_code)
    if p is None:
        raise HTTPException(status_code=404, detail=f"StockCode {stock_code} not found in the supplied dataset")
    return p


@app.get("/categories/risk")
def categories_risk():
    return {"categories": risk_engine.category_table()}


@app.get("/revenue-loss")
def revenue_loss(limit: int = Query(15, ge=1, le=100)):
    return risk_engine.revenue_loss(limit)


@app.get("/model/return-metrics")
def return_metrics():
    return risk_engine.metrics


@app.post("/order/analyze")
def analyze_order(req: OrderAnalysis):
    """Order-level Random Forest (unchanged /predict logic) + product-level risk for each selected product."""
    a = risk_engine.analyse_items([i.model_dump() for i in req.items])
    if a["unknown_codes"]:
        raise HTTPException(status_code=422, detail="Unknown or non-merchandise StockCodes: " + ", ".join(a["unknown_codes"]))
    if not a["lines"]:
        raise HTTPException(status_code=422, detail="None of the selected StockCodes are sellable products in the dataset")
    order = Order(total_amount=a["total_amount"], total_items=a["total_items"], is_guest=req.is_guest,
                  is_international=req.is_international, order_hour=req.order_hour)
    a["order_risk"] = predict_risk(order)
    # Rule: product-level warnings stay visible even when order-level risk is low.
    a["overall_note"] = ("Order-level risk is " + a["order_risk"]["risk_level"] + ", but "
                         + str(len(a["warnings"])) + " product-level warning(s) need review."
                         ) if a["warnings"] else None
    return a
