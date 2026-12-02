"""
generate_data.py
----------------
Generates a synthetic retail sales dataset for the RetailCo Kenya capstone project.

Usage (Python 3.9+, no extra dependencies required for the generator itself):
    python data/generate_data.py

Output:
    data/raw_sales.csv  (~5 000 rows, plus injected quality issues)

The script is deterministic: the same SEED always produces the same file,
ensuring reproducibility across machines.

Dependencies for the full analysis pipeline (notebooks) require Python 3.11
and the packages listed in requirements.txt (numpy, pandas, etc.).
The generator itself uses only the Python standard library so it can run
in any Python 3.9+ environment before the virtual environment is set up.
"""

import csv
import math
import random
import uuid
from datetime import date, timedelta
from pathlib import Path

# ── Configuration ────────────────────────────────────────────────────────────
SEED       = 42
N_ROWS     = 5_000
OUTPUT_PATH = Path(__file__).parent / "raw_sales.csv"

random.seed(SEED)

# ── Reference data ────────────────────────────────────────────────────────────
REGIONS         = ["Nairobi", "Coast", "Western", "Rift Valley"]
REGION_WEIGHTS  = [0.43,       0.25,    0.18,       0.14]

STORES = {
    "Nairobi":     ["STR-01", "STR-02", "STR-03", "STR-04"],
    "Coast":       ["STR-05", "STR-06", "STR-07"],
    "Western":     ["STR-08", "STR-09"],
    "Rift Valley": ["STR-10", "STR-11", "STR-12"],
}

CATEGORIES        = ["Electronics", "Apparel", "Home & Garden", "Food & Beverage", "Health & Beauty"]
CATEGORY_WEIGHTS  = [0.22,          0.25,       0.20,            0.18,              0.15]

PRODUCTS = {
    "Electronics":      [('Samsung TV 32"', 35_000), ("Bluetooth Speaker", 4_500),
                         ("Laptop Stand", 2_200),    ("USB-C Hub", 3_800), ("Wireless Earbuds", 7_200)],
    "Apparel":          [("Men's Polo Shirt", 1_800), ("Ladies Dress", 2_400),
                         ("Running Shoes", 5_500),   ("Denim Jeans", 3_200), ("Hoodie", 2_900)],
    "Home & Garden":    [("Stainless Kettle", 3_500), ("Non-stick Pan", 2_800),
                         ("Throw Pillow Set", 1_600), ("LED Desk Lamp", 2_100), ("Garden Hose", 1_900)],
    "Food & Beverage":  [("Organic Coffee 500g", 850), ("Mineral Water 12pk", 600),
                         ("Mixed Nuts 400g", 1_200), ("Green Tea 100 bags", 750), ("Protein Shake 1kg", 3_400)],
    "Health & Beauty":  [("Sunscreen SPF50", 1_100), ("Vitamin C Serum", 2_600),
                         ("Electric Toothbrush", 4_800), ("Yoga Mat", 3_100), ("Multivitamins 60s", 1_500)],
}

COGS_RATIOS = {
    "Electronics": 0.62, "Apparel": 0.45, "Home & Garden": 0.50,
    "Food & Beverage": 0.55, "Health & Beauty": 0.48,
}

PAYMENT_METHODS  = ["Cash", "Card", "Mobile Money"]
PAYMENT_WEIGHTS  = [0.25,   0.35,   0.40]

STATUSES = (["Completed"] * 6) + ["Returned", "Cancelled"]

DISCOUNT_OPTIONS = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
DISCOUNT_WEIGHTS = [0.40, 0.18, 0.15, 0.12, 0.08, 0.05, 0.02]

QTY_OPTIONS  = [1, 1, 1, 2, 2, 3, 4, 5]
LAG_OPTIONS  = [1, 2, 3, 4, 5, 7, 10, 14]
LAG_WEIGHTS  = [0.20, 0.25, 0.20, 0.15, 0.08, 0.05, 0.05, 0.02]

# Fake name parts (avoids Faker dependency for the generator)
FIRST_NAMES = ["Alice","Brian","Cynthia","David","Esther","Francis","Grace","Henry",
               "Irene","James","Kamau","Lydia","Moses","Nancy","Oliver","Priscilla",
               "Quentin","Rose","Samuel","Tabitha","Umar","Veronica","William","Xenia",
               "Yusuf","Zanele"]
LAST_NAMES  = ["Mwangi","Odhiambo","Kimani","Otieno","Kamau","Njoroge","Waweru",
               "Mugo","Omondi","Kariuki","Mutua","Njenga","Gitau","Makena","Ngugi",
               "Korir","Chebet","Rono","Langat","Kipchoge","Hassan","Omar","Said",
               "Mohamed","Aden","Abdi"]


# ── Helpers ───────────────────────────────────────────────────────────────────
def _weighted_choice(options, weights):
    """Return one item from options sampled according to weights."""
    total  = sum(weights)
    cutoff = random.uniform(0, total)
    running = 0.0
    for opt, w in zip(options, weights):
        running += w
        if running >= cutoff:
            return opt
    return options[-1]


def _make_product_id(category: str, name: str) -> str:
    prefix = "".join(w[0] for w in category.split()).upper()
    slug   = name.replace('"', "").replace("'", "").replace(" ", "_").upper()[:8]
    return f"{prefix}-{slug}"


def _fmt(value: float, decimals: int = 2) -> str:
    return f"{value:.{decimals}f}"


def _date_range(start: date, end: date):
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


# ── Generation ────────────────────────────────────────────────────────────────
def generate(n: int = N_ROWS) -> list[dict]:
    n_customers  = n // 5
    customer_ids = [f"CUST-{i:05d}" for i in range(1, n_customers + 1)]

    start_date = date(2025, 6, 1)
    end_date   = date(2026, 11, 30)

    records = []
    for _ in range(n):
        region       = _weighted_choice(REGIONS, REGION_WEIGHTS)
        store_id     = random.choice(STORES[region])
        category     = _weighted_choice(CATEGORIES, CATEGORY_WEIGHTS)
        product_name, base_price = random.choice(PRODUCTS[category])
        unit_price   = round(base_price * random.uniform(0.9, 1.1), 2)
        quantity     = random.choice(QTY_OPTIONS)
        discount     = _weighted_choice(DISCOUNT_OPTIONS, DISCOUNT_WEIGHTS)
        order_date   = _date_range(start_date, end_date)
        fulfill_days = _weighted_choice(LAG_OPTIONS, LAG_WEIGHTS)
        fulfill_date = order_date + timedelta(days=fulfill_days)
        gross_rev    = round(unit_price * quantity, 2)
        net_rev      = round(gross_rev * (1 - discount), 2)
        cogs         = round(gross_rev * COGS_RATIOS[category], 2)
        margin       = round(net_rev - cogs, 2)
        margin_pct   = round(margin / net_rev, 4) if net_rev > 0 else 0.0
        fname        = random.choice(FIRST_NAMES)
        lname        = random.choice(LAST_NAMES)

        records.append({
            "transaction_id":   str(uuid.uuid4()),
            "order_date":       order_date.isoformat(),
            "fulfillment_date": fulfill_date.isoformat(),
            "customer_id":      random.choice(customer_ids),
            "customer_name":    f"{fname} {lname}",
            "customer_email":   f"{fname.lower()}.{lname.lower()}@example.com",
            "customer_phone":   f"+2547{random.randint(10_000_000, 99_999_999)}",
            "region":           region,
            "store_id":         store_id,
            "product_id":       _make_product_id(category, product_name),
            "product_name":     product_name,
            "category":         category,
            "unit_price":       _fmt(unit_price),
            "quantity":         quantity,
            "discount_rate":    _fmt(discount, 2),
            "gross_revenue":    _fmt(gross_rev),
            "net_revenue":      _fmt(net_rev),
            "cogs":             _fmt(cogs),
            "gross_margin":     _fmt(margin),
            "gross_margin_pct": _fmt(margin_pct, 4),
            "payment_method":   _weighted_choice(PAYMENT_METHODS, PAYMENT_WEIGHTS),
            "order_status":     random.choice(STATUSES),
        })

    return records


def inject_quality_issues(records: list[dict]) -> list[dict]:
    """Introduce deliberate data-quality problems for the cleaning exercise."""
    n = len(records)

    # Completeness — ~3 % missing category
    for i in random.sample(range(n), k=int(n * 0.03)):
        records[i]["category"] = ""

    # Completeness — ~2 % missing quantity
    for i in random.sample(range(n), k=int(n * 0.02)):
        records[i]["quantity"] = ""

    # Consistency — ~4 % discount stored as percentage (e.g. 10.0 instead of 0.10)
    for i in random.sample(range(n), k=int(n * 0.04)):
        try:
            records[i]["discount_rate"] = _fmt(float(records[i]["discount_rate"]) * 100, 2)
        except ValueError:
            pass

    # Validity — ~1 % negative unit_price
    for i in random.sample(range(n), k=int(n * 0.01)):
        try:
            records[i]["unit_price"] = _fmt(-abs(float(records[i]["unit_price"])))
        except ValueError:
            pass

    # Uniqueness — ~1.5 % duplicate rows
    dup_indices = random.sample(range(n), k=int(n * 0.015))
    duplicates  = [dict(records[i]) for i in dup_indices]
    records.extend(duplicates)

    # Timeliness — ~0.8 % with fulfillment_date before order_date
    for i in random.sample(range(len(records)), k=max(1, int(len(records) * 0.008))):
        try:
            od = date.fromisoformat(records[i]["order_date"])
            records[i]["fulfillment_date"] = (od - timedelta(days=3)).isoformat()
        except (ValueError, KeyError):
            pass

    random.shuffle(records)
    return records


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating synthetic retail sales dataset …")
    records  = generate(N_ROWS)
    records  = inject_quality_issues(records)

    fieldnames = [
        "transaction_id", "order_date", "fulfillment_date",
        "customer_id", "customer_name", "customer_email", "customer_phone",
        "region", "store_id", "product_id", "product_name", "category",
        "unit_price", "quantity", "discount_rate",
        "gross_revenue", "net_revenue", "cogs", "gross_margin", "gross_margin_pct",
        "payment_method", "order_status",
    ]

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Saved {len(records):,} rows  →  {OUTPUT_PATH}")
