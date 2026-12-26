"""Transaction, revenue, pricing-tier, and payment-channel analysis module (Phase 6).

Separates Free (``Amount == 0``) from Paid (``Amount > 0``) transactions so
payment-method and average-transaction metrics are never distorted by zero-cost
enrollments.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from config.settings import CHARTS_DIR, PROCESSED_DATA_DIR, ensure_directories
from dashboard.components.crimson_theme import (
    CRIMSON_COLORWAY,
    apply_crimson_matplotlib,
)

sns.set_theme(style="darkgrid", palette=CRIMSON_COLORWAY)
apply_crimson_matplotlib()


def analyze_transactions(master: pd.DataFrame) -> Dict[str, Any]:
    """Module 6: Transaction amounts, payment methods, monthly revenue, and Free vs Paid."""
    paid = master[master["IsPaidTransaction"]]
    free = master[~master["IsPaidTransaction"]]

    summary = {
        "total_transactions": int(len(master)),
        "paid_transactions": int(len(paid)),
        "paid_share_pct": round(len(paid) / len(master) * 100, 2),
        "free_transactions": int(len(free)),
        "free_share_pct": round(len(free) / len(master) * 100, 2),
        "total_revenue": round(float(master["Amount"].sum()), 2),
        "avg_tx_value_all": round(float(master["Amount"].mean()), 2),
        "avg_tx_value_paid": round(float(paid["Amount"].mean()), 2),
        "median_tx_value_paid": round(float(paid["Amount"].median()), 2),
        "std_tx_value_paid": round(float(paid["Amount"].std()), 2),
        "min_tx_value_paid": round(float(paid["Amount"].min()), 2),
        "max_tx_value_paid": round(float(paid["Amount"].max()), 2),
    }

    payment_summary = (
        master.groupby(["PaymentMethod", "CourseType"], as_index=False)
        .agg(Transactions=("TransactionID", "count"), Revenue=("Amount", "sum"))
    )
    payment_summary["Revenue"] = payment_summary["Revenue"].round(2)

    monthly_revenue = (
        master.groupby("EnrollmentYearMonth", as_index=False)
        .agg(
            Transactions=("TransactionID", "count"),
            ObservedDays=("EnrollmentDay", "nunique"),
            PaidTx=("IsPaidTransaction", "sum"),
            FreeTx=("IsPaidTransaction", lambda s: int((~s).sum())),
            TotalRevenue=("Amount", "sum"),
        )
        .sort_values("EnrollmentYearMonth")
    )
    monthly_revenue["TotalRevenue"] = monthly_revenue["TotalRevenue"].round(2)
    monthly_revenue["AvgDailyRevenue"] = (
        monthly_revenue["TotalRevenue"] / monthly_revenue["ObservedDays"]
    ).round(2)
    monthly_revenue["AvgPaidTxValue"] = (
        monthly_revenue["TotalRevenue"] / monthly_revenue["PaidTx"]
    ).round(2)

    price_tier_summary = (
        master.groupby("CoursePriceCategory", as_index=False)
        .agg(
            Transactions=("TransactionID", "count"),
            TotalRevenue=("Amount", "sum"),
            AvgAmount=("Amount", "mean"),
        )
    )
    price_tier_summary["TxSharePct"] = (
        price_tier_summary["Transactions"] / len(master) * 100
    ).round(2)
    price_tier_summary["RevSharePct"] = (
        price_tier_summary["TotalRevenue"] / master["Amount"].sum() * 100
    ).round(2)
    price_tier_summary["TotalRevenue"] = price_tier_summary["TotalRevenue"].round(2)
    price_tier_summary["AvgAmount"] = price_tier_summary["AvgAmount"].round(2)

    return {
        "summary": summary,
        "payment_summary": payment_summary,
        "monthly_revenue": monthly_revenue,
        "price_tier_summary": price_tier_summary,
    }


def generate_transaction_charts(
    results: Dict[str, Any],
    charts_dir: Optional[Path] = None,
) -> Dict[str, Path]:
    """Generate monthly revenue and price-tier contribution charts."""
    out_dir = Path(charts_dir) if charts_dir is not None else CHARTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: Dict[str, Path] = {}

    # 1. Monthly Total Revenue & Avg Daily Revenue
    mr = results["monthly_revenue"]
    fig, ax1 = plt.subplots(figsize=(11, 5.2))
    ax1.bar(mr["EnrollmentYearMonth"], mr["TotalRevenue"], color="#A5002B", alpha=0.90, label="Monthly Revenue")
    ax1.set_ylabel("Total Revenue (Unit Unspecified)", color="#F5F5F5")
    ax1.set_xlabel("Month (2025; 31st-of-month dates absent)")
    ax1.tick_params(axis="x", rotation=35)
    ax2 = ax1.twinx()
    ax2.plot(mr["EnrollmentYearMonth"], mr["AvgDailyRevenue"], color="#FF8295", marker="o", linewidth=2.4, label="Avg Daily Revenue")
    ax2.set_ylabel("Avg Revenue / Observed Day", color="#FF8295")
    ax1.set_title("Monthly Transaction Revenue & Daily Run-Rate (2025)", fontsize=13, fontweight="bold")
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="upper left")
    plt.tight_layout()
    p = out_dir / "monthly_revenue_line_bar.png"
    fig.savefig(p, dpi=150)
    plt.close(fig)
    saved["monthly_revenue_line_bar"] = p

    return saved


def run_transaction_analysis(
    processed_dir: Optional[Path] = None,
    charts_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Execute Module 6 transaction analysis and save charts."""
    ensure_directories()
    pdir = Path(processed_dir) if processed_dir is not None else PROCESSED_DATA_DIR
    master = pd.read_csv(pdir / "master_dataset.csv", parse_dates=["TransactionDate"])
    results = analyze_transactions(master)
    charts = generate_transaction_charts(results, charts_dir=charts_dir)
    return {"results": results, "charts": charts}
