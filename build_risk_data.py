"""Builds product / category risk tables from the supplied CSVs only.
Run:  python build_risk_data.py   (outputs to risk_data/)
Does not touch order_risk_model.pkl or features.pkl."""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, average_precision_score

D = Path(__file__).resolve().parent
OUT = D / "risk_data"; OUT.mkdir(exist_ok=True)
MIN_UNITS, LOW_MAX, MOD_MAX = 20, 5.0, 15.0

p = pd.read_csv(D/"product_features.csv", dtype={"StockCode": str})
raw = pd.read_csv(D/"online_retail.csv", encoding="utf-8-sig", dtype={"StockCode": str})

# ---- 1. categorisation (keyword based; order matters) ----
RULES = [
 ("Lighting & candles", r"LIGHT|LAMP|CANDLE|T-LIGHT|TEALIGHT|LANTERN|HOLDER.*(CANDLE|TEA)|FAIRY|LED|NIGHT LIGHT|CHANDELIER|INCENSE|FLARE"),
 ("Garden & outdoor", r"GARDEN|PLANT|SEED|FLOWER POT|WATERING|BIRD|OUTDOOR|PICNIC|PARASOL|HERB|WELLY|TROWEL|BBQ|BUNTING|BENCH|WINDMILL|POND"),
 ("Toys, games & children's items", r"TOY|GAME|PUZZLE|DOLL|CHILDREN|KIDS|BABY|PLAYHOUSE|SKITTLE|DOMINO|JIGSAW|BALLOON|TEDDY|CHILD|PLAY|MONEY BOX|PENNY|SOLDIER|DINOSAUR|SPACEBOY|SPACE BOY|DOLLY|YO-YO|LUDO|MARBLE"),
 ("Beauty & personal care", r"SOAP|BATH|COSMETIC|MAKE UP|MAKEUP|PERFUME|LIP|NAIL|MIRROR|HAIR|SPONGE|TOWEL|SLIPPER|MANICURE|HAND CREAM|TOOTH|COMB|SHOWER|WASH BAG"),
 ("Food & drinks", r"CAKE|BISCUIT|TEA\b|COFFEE|CHOCOLATE|COOKIE|JAM\b|SWEET|CANDY|SPICE|SUGAR|SNACK|DRINK|BOTTLE.*WATER|LOLLY|HONEY|SALT|PEPPER|TREAT|CUPCAKE|MUFFIN|BAKING|BREAD|SYRUP|MARSHMALLOW|PASTA|SAUCE|COCKTAIL"),
 ("Kitchen & dining", r"MUG|CUP|PLATE|BOWL|CUTLERY|KNIFE|FORK|SPOON|KITCHEN|TEAPOT|JUG|JAR|TIN\b|TRAY|NAPKIN|PLACEMAT|COASTER|APRON|OVEN|GLASS|DISH|SAUCER|TEASPOON|COOK|BREAD BIN|CAKE STAND|COLANDER|GRATER|MIXING|LUNCH|BOTTLE|CANISTER|STORAGE|TEA TOWEL|EGG|SALAD|PANTRY|CONTAINER|MEASURING|WHISK|CORKSCREW|STRAINER|TUMBLER"),
 ("Stationery, books & crafts", r"CARD|NOTEBOOK|BOOK|PEN\b|PENCIL|PAPER|WRAP|RIBBON|STICKER|CRAFT|ENVELOPE|STAMP|DIARY|ALBUM|CALENDAR|POSTCARD|GIFT TAG|TAG|MARKER|ERASER|RULER|STATIONERY|SCISSOR|GLUE|SEWING|KNITTING|BEAD|CRAYON|PAINT|FOLDER|PLANNER|JOURNAL|PARCEL|SCRAPBOOK|CHALK|WRITING|SET OF \d+ .*(CARD|TAG)|BADGE|BAG\b.*GIFT"),
 ("Apparel & fashion accessories", r"BAG|PURSE|SCARF|HAT|GLOVE|JEWEL|NECKLACE|BRACELET|EARRING|RING\b|BROOCH|WALLET|SOCK|UMBRELLA|HAIRBAND|HAIRCLIP|HAIR SLIDE|SHAWL|FAN\b|SUNGLASS|PASHMINA|BANGLE|PENDANT|CHARM|KEYRING|KEY RING|SHOPPER|TOTE|RUCKSACK|BACKPACK|HANDBAG|CLIP|NECKLACE|JEWELLERY|WASHBAG"),
 ("Home decor & furnishings", r"FRAME|CUSHION|CURTAIN|RUG|VASE|CLOCK|SIGN|DOORMAT|DECORATION|ORNAMENT|WALL|HEART|HOOK|BASKET|BOX\b|SHELF|CABINET|DRAWER|STOOL|CHAIR|TABLE|BLANKET|QUILT|PILLOW|DOOR|WREATH|CHRISTMAS|XMAS|HANGING|STAR|ANGEL|BELL|GARLAND|FIGURINE|STATUE|SCENTED|POT\b|PLAQUE|HOOK|COAT|HANGER|WINDOW|PHOTO|PICTURE|CERAMIC|WOODEN|METAL|TIN SIGN|NURSERY|DOORSTOP|MAGNET|PARASOL|SNOWFLAKE|LETTER|NUMBER|BUNNY|FELT|FLOWER|BUTTERFLY|RETROSPOT|VINTAGE|DECOR"),
]
NON_MERCH = r"^(POST|M|D|S|DOT|CRUK|BANK CHARGES|AMAZONFEE|C2|B|ADJUST\d*|ADJUST|PADS|TEST\d*|gift_.*|DCGS.*)$"
# Match complete words (including common plural forms), and prioritize object type
# over decorative themes. Ambiguous descriptions remain reviewable, not verified.
OVERRIDES = [
 ("Kitchen & dining", r"CAKE STANDS?|CAKE CASES?|CAKE TINS?|CAKE PLATES?|TEA TOWELS?|TEA POTS?|TEAPOTS?|TEA COSIES?|COFFEE MUGS?|LUNCH BAGS?|LUNCH BOXES?|BISCUIT TINS?|COOKIE CUTTERS?|BAKING CASES?|SUGAR BOWLS?|SALT AND PEPPER|JAM JARS?|WATER BOTTLES?"),
 ("Lighting & candles", r"T[ -]?LIGHTS?|TEALIGHTS?|CANDLE HOLDERS?|LANTERNS?|LAMPS?"),
 ("Stationery, books & crafts", r"GREETING CARDS?|GIFT WRAP|GIFT TAGS?|NOTEBOOKS?|STICKERS?|PAPER NAPKINS?"),
 ("Apparel & fashion accessories", r"HANDBAGS?|SHOPPING BAGS?|HAIR CLIPS?|HAIR BANDS?|KEY ?RINGS?|NECKLACES?|BRACELETS?|EARRINGS?"),
]
# Food-themed merchandise is not evidence of edible food. Only explicit edible descriptions qualify.
RULES = [(cat, rx) for cat, rx in RULES if cat != "Food & drinks"]
def matches(rx, n):
    return re.search(r"(?<![A-Z0-9])(?:" + rx + r")(?:S|ES)?(?![A-Z0-9])", n)
def classify(code, name):
    if re.match(NON_MERCH, code, re.I): return "Non-merchandise (fees/adjustments)", "Excluded code", ""
    n = str(name).upper()
    candidates = [cat for cat, rx in RULES if matches(rx, n)]
    for cat, rx in OVERRIDES:
        if matches(rx, n): return cat, "Object-type rule; unverified", " | ".join(candidates)
    if len(candidates) == 1: return candidates[0], "Single keyword category; unverified", candidates[0]
    if candidates: return candidates[0], "Multiple matches; review", " | ".join(candidates)
    return "Other / miscellaneous", "No clear match; review", ""
def categorise(code, name): return classify(code, name)[0]
p[["Category", "CategoryReview", "CategoryCandidates"]] = pd.DataFrame([classify(c,n) for c,n in zip(p.StockCode,p.ProductName)], index=p.index)
p["IsMerchandise"] = p.Category != "Non-merchandise (fees/adjustments)"

# ---- 2. product risk (historical return rate) ----
def level(rate, sold):
    if sold < MIN_UNITS or pd.isna(rate): return "Insufficient Data"
    if rate <= LOW_MAX: return "Low"
    if rate <= MOD_MAX: return "Moderate"
    return "High"
p["ReturnRate"] = p.TotalReturned / (p.TotalSold + p.TotalReturned).replace(0, np.nan) * 100  # legacy project credit/return share, not a cohort return probability
p["RiskLevel"] = [level(r, s) for r, s in zip(p.ReturnRate, p.TotalSold)]
p["ReturnedValue"] = (p.TotalReturned * p.AveragePrice).round(2)   # estimated: units returned x avg price
p["CancelLines"] = 0

# cancellation-line history from raw C-invoices (same underlying records as returns, shown as supporting evidence)
raw["inv"] = raw.InvoiceNo.astype(str)
c = raw[raw.inv.str.startswith("C")]
cl = c.groupby("StockCode").size()
sl = raw[(~raw.inv.str.startswith("C")) & (raw.Quantity > 0)].groupby("StockCode").size()
p["CancelLines"] = p.StockCode.map(cl).fillna(0).astype(int)
p["SaleLines"] = p.StockCode.map(sl).fillna(0).astype(int)
p["CancelLineRate"] = (p.CancelLines / (p.CancelLines + p.SaleLines).replace(0, np.nan) * 100).round(2).fillna(0)

# ---- 3. category risk ----
m = p[p.IsMerchandise]
g = m.groupby("Category").agg(Products=("StockCode", "count"), UnitsSold=("TotalSold", "sum"),
    UnitsReturned=("TotalReturned", "sum"), Revenue=("TotalRevenue", "sum"), ReturnedValue=("ReturnedValue", "sum")).reset_index()
g["ReturnRate"] = (g.UnitsReturned / (g.UnitsSold + g.UnitsReturned) * 100)
g["RiskLevel"] = [level(r, s) for r, s in zip(g.ReturnRate, g.UnitsSold)]
g["HighRiskProducts"] = g.Category.map(m[m.RiskLevel == "High"].groupby("Category").size()).fillna(0).astype(int)
g["ReturnedValue"] = g.ReturnedValue.round(2); g["Revenue"] = g.Revenue.round(2)
g = g.sort_values("ReturnedValue", ascending=False)
cat_rate = g.set_index("Category").ReturnRate.to_dict()
p["CategoryReturnRate"] = p.Category.map(cat_rate)

# ---- 4. return-likelihood model (out-of-time, separate from order model) ----
# Use the same raw source and date parser for both time windows; the supplied
# sales extract is a subset and its parsed dates are not used here.
raw["dt"] = pd.to_datetime(raw.InvoiceDate, format="%d-%m-%Y %H:%M", errors="coerce")
raw = raw.dropna(subset=["dt"]).drop_duplicates()
valid = raw[(raw.UnitPrice > 0) & raw.StockCode.isin(p.loc[p.IsMerchandise,"StockCode"])]
sales = valid[(~valid.inv.str.startswith("C")) & (valid.Quantity > 0)]
credits = valid[valid.inv.str.startswith("C") & (valid.Quantity < 0)]
CUT = pd.Timestamp("2011-07-01")
def agg(sales, credits):
    a = sales.groupby("StockCode").agg(sold=("Quantity", "sum"), orders=("InvoiceNo", "nunique"), price=("UnitPrice", "mean"), cust=("CustomerID", "nunique"), name=("Description", "first"))
    a["ret"] = -credits.groupby("StockCode").Quantity.sum().reindex(a.index).fillna(0)
    a["rate"] = a.ret / (a.sold + a.ret) * 100
    return a
A = agg(sales[sales.dt < CUT], credits[credits.dt < CUT]); B = agg(sales[sales.dt >= CUT], credits[credits.dt >= CUT])
A = A[A.sold >= MIN_UNITS]; B = B[B.sold >= MIN_UNITS]
idx = A.index.intersection(B.index)
X = A.loc[idx].copy(); X["cat"] = [categorise(i,n) for i,n in zip(X.index,X.name)]
X["lprice"] = np.log1p(X.price); X["lsold"] = np.log1p(X.sold)
X = pd.concat([X[["lprice", "lsold", "orders", "cust", "rate"]], pd.get_dummies(X.cat, prefix="c")], axis=1)
y = (B.loc[idx].rate > LOW_MAX).astype(int)
# Every displayed score is from a fold that never trained on that product.
# This is retrospective validation, NOT a forecast after the dataset ends.
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
prob = pd.Series(index=X.index, dtype=float)
for train, test in cv.split(X,y):
    rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, class_weight="balanced", random_state=42, n_jobs=-1)
    rf.fit(X.iloc[train], y.iloc[train]); prob.iloc[test] = rf.predict_proba(X.iloc[test])[:,1]
p["ReturnLikelihood"] = p.StockCode.map(prob).round(3)
metrics = {"task": "Retrospective product credit/return-share ranking", "label": "Credit/return share above 5% in Jul-Dec 2011; inputs before Jul 2011", "n_products": len(idx), "n_train": None, "n_test": len(idx), "folds": 5,
 "positive_share": round(float(y.mean()),3), "roc_auc_model": round(float(roc_auc_score(y,prob)),3), "roc_auc_baseline_past_return_rate_only": round(float(roc_auc_score(y,X.rate)),3), "avg_precision_model": round(float(average_precision_score(y,prob)),3), "avg_precision_baseline": round(float(average_precision_score(y,X.rate)),3),
 "note": "Five-fold out-of-fold product scores; time-separated inputs and outcomes. Scores are uncalibrated, retrospective, and restricted to products with at least 20 sold units in both periods. Credits may include cancellations and physical returns. Not a live forecast.",
 "cancellation_prediction": "Not built: no original-order link or fulfilment/return status. Separate cancellation and physical-return labels cannot be verified."}

# ---- 5. explanations ----
def explain(r):
    pts = []
    if not r.IsMerchandise: return "Fee/adjustment code, not a sellable product."
    if r.RiskLevel == "Insufficient Data":
        pts.append(f"Only {int(r.TotalSold)} units sold (minimum {MIN_UNITS} needed). Zero returns on so little history does not mean low risk.")
        if pd.notna(r.CategoryReturnRate): pts.append(f"Category reference ({r.Category}): {r.CategoryReturnRate:.1f}% return rate.")
        return " ".join(pts)
    pts.append(f"Historical credit/return share {r.ReturnRate:.1f}% ({int(r.TotalReturned)} credited/returned units vs {int(r.TotalSold)} sold) places it in the {r.RiskLevel} band.")
    if pd.notna(r.CategoryReturnRate):
        d = r.ReturnRate - r.CategoryReturnRate
        pts.append(f"That is {'above' if d > 0 else 'below' if d < 0 else 'equal to'} its category average of {r.CategoryReturnRate:.1f}%.")
    if r.CancelLines: pts.append(f"{int(r.CancelLines)} cancellation/return invoice lines recorded.")
    if r.AveragePrice >= 10: pts.append(f"Higher unit price (£{r.AveragePrice:.2f}) increases the financial exposure per return.")
    if r.ReturnedValue >= 500: pts.append(f"Estimated returned value £{r.ReturnedValue:,.0f}.")
    return " ".join(pts)
p["Explanation"] = p.apply(explain, axis=1)

cols = ["StockCode", "ProductName", "Category", "IsMerchandise", "AveragePrice", "TotalSold", "TotalReturned", "ReturnRate",
        "RiskLevel", "NumberOfOrders", "UniqueCustomers", "TotalRevenue", "ReturnedValue", "CancelLines", "CancelLineRate",
        "CategoryReturnRate", "ReturnLikelihood", "Explanation", "CategoryReview", "CategoryCandidates"]
p[cols].to_csv(OUT/"product_risk.csv", index=False)
g.to_csv(OUT/"category_risk.csv", index=False)
p.loc[p.IsMerchandise, ["StockCode", "ProductName", "Category", "CategoryReview", "CategoryCandidates"]].to_csv(OUT/"category_review.csv", index=False)
json.dump(metrics, open(OUT/"return_model_metrics.json", "w"), indent=2)
print(p.Category.value_counts()); print(p.RiskLevel.value_counts()); print(g); print(json.dumps(metrics, indent=2))
