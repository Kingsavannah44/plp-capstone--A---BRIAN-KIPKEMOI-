"""
src/cleaning.py
---------------
Reusable cleaning function for the RetailCo Kenya sales dataset.

Public API
----------
    clean_sales(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]

Returns
-------
    clean_df   : pd.DataFrame  — cleaned, analysis-ready DataFrame
    log_df     : pd.DataFrame  — structured cleaning log

Cleaning Log Schema
-------------------
    dimension   : str   — quality dimension (completeness, consistency, …)
    check       : str   — description of the check performed
    issue       : str   — description of the problem found
    action      : str   — transformation applied
    rows_affected: int  — number of rows changed or removed
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# ── Constants ─────────────────────────────────────────────────────────────────
_PII_COLUMNS = ["customer_name", "customer_email", "customer_phone"]

_REQUIRED_COLUMNS = [
    "transaction_id", "order_date", "fulfillment_date",
    "customer_id", "region", "store_id",
    "product_id", "product_name", "category",
    "unit_price", "quantity", "discount_rate",
    "gross_revenue", "net_revenue", "cogs",
    "gross_margin", "gross_margin_pct",
    "payment_method", "order_status",
]

_VALID_CATEGORIES   = {"Electronics", "Apparel", "Home & Garden", "Food & Beverage", "Health & Beauty"}
_VALID_REGIONS      = {"Nairobi", "Coast", "Western", "Rift Valley"}
_VALID_STATUSES     = {"Completed", "Returned", "Cancelled"}
_VALID_PAYMENTS     = {"Cash", "Card", "Mobile Money"}


# ── Helper ────────────────────────────────────────────────────────────────────
def _log_entry(dimension: str, check: str, issue: str, action: str, rows_affected: int) -> dict:
    return {
        "dimension":     dimension,
        "check":         check,
        "issue":         issue,
        "action":        action,
        "rows_affected": int(rows_affected),
    }


# ── Main function ─────────────────────────────────────────────────────────────
def clean_sales(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Accept a raw sales DataFrame and return a cleaned copy plus a cleaning log.

    Parameters
    ----------
    raw_df : pd.DataFrame
        Raw sales data as loaded from raw_sales.csv.

    Returns
    -------
    clean_df : pd.DataFrame
        Analysis-ready DataFrame with PII removed and all quality issues resolved.
    log_df : pd.DataFrame
        One row per quality check, recording dimension, issue found, action taken,
        and number of rows affected.
    """
    df = raw_df.copy()
    log: list[dict] = []

    # ── 1. Privacy — drop PII columns ─────────────────────────────────────────
    pii_present = [c for c in _PII_COLUMNS if c in df.columns]
    if pii_present:
        df.drop(columns=pii_present, inplace=True)
        log.append(_log_entry(
            "privacy",
            "Remove personally identifiable columns",
            f"Columns present: {pii_present}",
            f"Dropped columns {pii_present}",
            0,
        ))

    # ── 2. Completeness — missing values ──────────────────────────────────────
    # 2a. Drop rows where transaction_id or order_date is null (anchor fields)
    before = len(df)
    df.dropna(subset=["transaction_id", "order_date"], inplace=True)
    rows_removed = before - len(df)
    log.append(_log_entry(
        "completeness",
        "Null check on anchor fields (transaction_id, order_date)",
        f"{rows_removed} rows missing anchor fields",
        "Dropped rows with null transaction_id or order_date",
        rows_removed,
    ))

    # 2b. Impute missing category with mode
    missing_cat = df["category"].isna().sum()
    if missing_cat > 0:
        mode_cat = df["category"].mode()[0]
        df["category"].fillna(mode_cat, inplace=True)
        log.append(_log_entry(
            "completeness",
            "Null check on category",
            f"{missing_cat} rows missing category",
            f"Imputed with mode value '{mode_cat}'",
            missing_cat,
        ))
    else:
        log.append(_log_entry("completeness", "Null check on category", "No nulls found", "No action", 0))

    # 2c. Impute missing quantity with median (integer)
    missing_qty = df["quantity"].isna().sum()
    if missing_qty > 0:
        median_qty = int(df["quantity"].median())
        df["quantity"].fillna(median_qty, inplace=True)
        log.append(_log_entry(
            "completeness",
            "Null check on quantity",
            f"{missing_qty} rows missing quantity",
            f"Imputed with median value {median_qty}",
            missing_qty,
        ))
    else:
        log.append(_log_entry("completeness", "Null check on quantity", "No nulls found", "No action", 0))

    # 2d. Remaining nulls across all required columns
    remaining_nulls = df[_REQUIRED_COLUMNS].isnull().sum().sum()
    before = len(df)
    df.dropna(subset=[c for c in _REQUIRED_COLUMNS if c in df.columns], inplace=True)
    rows_removed = before - len(df)
    log.append(_log_entry(
        "completeness",
        "Null check on all required columns",
        f"{remaining_nulls} remaining null values across required columns",
        f"Dropped {rows_removed} rows with unresolvable nulls",
        rows_removed,
    ))

    # ── 3. Consistency — discount_rate stored as percentage ───────────────────
    pct_mask = df["discount_rate"] > 1.0
    pct_count = pct_mask.sum()
    if pct_count > 0:
        df.loc[pct_mask, "discount_rate"] = df.loc[pct_mask, "discount_rate"] / 100
        log.append(_log_entry(
            "consistency",
            "discount_rate range check (expected 0–1)",
            f"{pct_count} rows with discount_rate > 1 (stored as percentage)",
            "Divided by 100 to convert to decimal fraction",
            pct_count,
        ))
    else:
        log.append(_log_entry("consistency", "discount_rate range check", "No inconsistencies found", "No action", 0))

    # Recompute derived columns after discount fix
    df["net_revenue"]      = (df["gross_revenue"] * (1 - df["discount_rate"])).round(2)
    df["gross_margin"]     = (df["net_revenue"] - df["cogs"]).round(2)
    df["gross_margin_pct"] = np.where(
        df["net_revenue"] > 0,
        (df["gross_margin"] / df["net_revenue"]).round(4),
        0.0,
    )

    # ── 4. Validity ───────────────────────────────────────────────────────────
    # 4a. Negative unit_price
    neg_price = (df["unit_price"] < 0).sum()
    if neg_price > 0:
        df.loc[df["unit_price"] < 0, "unit_price"] = df.loc[df["unit_price"] < 0, "unit_price"].abs()
        log.append(_log_entry(
            "validity",
            "unit_price non-negative check",
            f"{neg_price} rows with negative unit_price",
            "Converted to absolute value",
            neg_price,
        ))
    else:
        log.append(_log_entry("validity", "unit_price non-negative check", "No invalid values found", "No action", 0))

    # 4b. category membership check
    invalid_cat = (~df["category"].isin(_VALID_CATEGORIES)).sum()
    if invalid_cat > 0:
        before = len(df)
        df = df[df["category"].isin(_VALID_CATEGORIES)].copy()
        log.append(_log_entry(
            "validity",
            "category membership check",
            f"{invalid_cat} rows with unknown category values",
            f"Dropped {before - len(df)} rows with invalid categories",
            before - len(df),
        ))
    else:
        log.append(_log_entry("validity", "category membership check", "All values valid", "No action", 0))

    # 4c. order_status membership
    invalid_status = (~df["order_status"].isin(_VALID_STATUSES)).sum()
    if invalid_status > 0:
        before = len(df)
        df = df[df["order_status"].isin(_VALID_STATUSES)].copy()
        log.append(_log_entry(
            "validity",
            "order_status membership check",
            f"{invalid_status} rows with unknown status values",
            f"Dropped {before - len(df)} rows",
            before - len(df),
        ))
    else:
        log.append(_log_entry("validity", "order_status membership check", "All values valid", "No action", 0))

    # ── 5. Accuracy — recalculate derived fields ──────────────────────────────
    expected_gross = (df["unit_price"] * df["quantity"]).round(2)
    mismatch = (df["gross_revenue"] - expected_gross).abs() > 0.02
    mismatch_count = mismatch.sum()
    if mismatch_count > 0:
        df.loc[mismatch, "gross_revenue"] = expected_gross[mismatch]
        log.append(_log_entry(
            "accuracy",
            "gross_revenue cross-check (unit_price × quantity)",
            f"{mismatch_count} rows where gross_revenue ≠ unit_price × quantity",
            "Recomputed gross_revenue from unit_price and quantity",
            mismatch_count,
        ))
    else:
        log.append(_log_entry("accuracy", "gross_revenue cross-check", "All values consistent", "No action", 0))

    # Recompute all derived columns with corrected base values
    df["gross_revenue"]    = (df["unit_price"] * df["quantity"]).round(2)
    df["net_revenue"]      = (df["gross_revenue"] * (1 - df["discount_rate"])).round(2)
    df["cogs"]             = df["gross_revenue"] * df["category"].map(
        {"Electronics": 0.62, "Apparel": 0.45, "Home & Garden": 0.50,
         "Food & Beverage": 0.55, "Health & Beauty": 0.48}
    ).round(2)
    df["gross_margin"]     = (df["net_revenue"] - df["cogs"]).round(2)
    df["gross_margin_pct"] = np.where(
        df["net_revenue"] > 0,
        (df["gross_margin"] / df["net_revenue"]).round(4),
        0.0,
    )
    log.append(_log_entry(
        "accuracy",
        "Recompute all derived financial columns",
        "Derived columns may reflect earlier errors",
        "Recomputed gross_revenue, net_revenue, cogs, gross_margin, gross_margin_pct from base fields",
        0,
    ))

    # ── 6. Uniqueness — duplicate transactions ────────────────────────────────
    dup_count = df.duplicated(subset=["transaction_id"]).sum()
    if dup_count > 0:
        before = len(df)
        df.drop_duplicates(subset=["transaction_id"], keep="first", inplace=True)
        log.append(_log_entry(
            "uniqueness",
            "Duplicate transaction_id check",
            f"{dup_count} duplicate transaction_id values",
            f"Kept first occurrence, dropped {before - len(df)} duplicates",
            before - len(df),
        ))
    else:
        log.append(_log_entry("uniqueness", "Duplicate transaction_id check", "No duplicates found", "No action", 0))

    # ── 7. Timeliness — fulfillment before order ──────────────────────────────
    df["order_date"]       = pd.to_datetime(df["order_date"], errors="coerce")
    df["fulfillment_date"] = pd.to_datetime(df["fulfillment_date"], errors="coerce")

    df["fulfillment_lag_days"] = (df["fulfillment_date"] - df["order_date"]).dt.days

    bad_dates = (df["fulfillment_lag_days"] < 0).sum()
    if bad_dates > 0:
        df.loc[df["fulfillment_lag_days"] < 0, "fulfillment_date"] = (
            df.loc[df["fulfillment_lag_days"] < 0, "order_date"] + pd.Timedelta(days=1)
        )
        df["fulfillment_lag_days"] = (df["fulfillment_date"] - df["order_date"]).dt.days
        log.append(_log_entry(
            "timeliness",
            "fulfillment_date >= order_date check",
            f"{bad_dates} rows where fulfillment_date < order_date",
            "Set fulfillment_date = order_date + 1 day for affected rows",
            bad_dates,
        ))
    else:
        log.append(_log_entry("timeliness", "fulfillment_date >= order_date check", "No anomalies found", "No action", 0))

    # ── 8. Final type enforcement ─────────────────────────────────────────────
    df["quantity"] = df["quantity"].astype(int)

    # ── Build log DataFrame ───────────────────────────────────────────────────
    log_df = pd.DataFrame(log)

    return df.reset_index(drop=True), log_df
