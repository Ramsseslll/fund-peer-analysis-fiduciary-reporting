"""Reproducible fund peer analysis and source-quality controls.

Uses only Python's standard library. All fund records are constructed example
inputs, not third-party fund disclosures. Run from the repository root:
python -m src.peer_analysis
"""
from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "fund_peer_input.csv"
OUT = ROOT / "reports"
REVIEW_DATE = date(2026, 9, 30)
MAX_RECORD_AGE_DAYS = 120
FEE_DIFFERENCE_TOLERANCE_BPS = 1.0

FIELDS_NUMERIC = (
    "aum_usd_m", "advisory_fee_pct", "distribution_fee_pct", "other_expenses_pct",
    "reported_expense_ratio_pct", "return_1y_pct", "benchmark_1y_pct",
    "return_3y_ann_pct", "benchmark_3y_ann_pct", "nav_per_share_usd",
    "market_price_usd",
)


def load_funds(path: Path = DATA) -> list[dict]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("The source file contains no fund records")
    for row in rows:
        for field in FIELDS_NUMERIC:
            raw = row[field].strip()
            row[field] = None if not raw else float(raw)
        row["data_as_of"] = date.fromisoformat(row["data_as_of"])
    ids = [row["fund_id"] for row in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate fund_id in the source file")
    return rows


def basis_points(percent_as_decimal: float | None) -> float | None:
    return None if percent_as_decimal is None else round(percent_as_decimal * 10000, 1)


def percentage_points(percent_as_decimal: float | None) -> float | None:
    return None if percent_as_decimal is None else round(percent_as_decimal * 100, 2)


def calculate_peer_stats(funds: list[dict]) -> dict[str, dict]:
    groups = defaultdict(list)
    for row in funds:
        groups[row["peer_group"]].append(row)
    stats = {}
    for group, members in groups.items():
        expense = [r["reported_expense_ratio_pct"] for r in members if r["reported_expense_ratio_pct"] is not None]
        alpha = [r["return_1y_pct"] - r["benchmark_1y_pct"] for r in members
                 if r["return_1y_pct"] is not None and r["benchmark_1y_pct"] is not None]
        stats[group] = {
            "count": len(members),
            "average_expense_ratio_pct": mean(expense),
            "median_expense_ratio_pct": median(expense),
            "average_1y_excess_return_pct": mean(alpha) if alpha else None,
            "valid_1y_comparisons": len(alpha),
        }
    return stats


def evaluate_fund(fund: dict, peers: dict[str, dict], review_date: date = REVIEW_DATE) -> dict:
    mandatory = ("fund_id", "fund_name", "peer_group", "vehicle", "benchmark")
    if any(not fund.get(key) for key in mandatory):
        raise ValueError("Missing required fund identity or benchmark label")
    for field in ("advisory_fee_pct", "distribution_fee_pct", "other_expenses_pct", "reported_expense_ratio_pct"):
        value = fund[field]
        if value is None or value < 0:
            raise ValueError(f"Invalid fee field {field} for {fund['fund_id']}")
    if fund["data_as_of"] > review_date:
        raise ValueError(f"Future-dated record for {fund['fund_id']}")
    if fund["return_1y_pct"] is None or fund["return_3y_ann_pct"] is None:
        raise ValueError(f"Missing fund return for {fund['fund_id']}")

    component_total = sum(fund[key] for key in ("advisory_fee_pct", "distribution_fee_pct", "other_expenses_pct"))
    expense = fund["reported_expense_ratio_pct"]
    fee_difference_bps = basis_points(expense - component_total)
    record_age_days = (review_date - fund["data_as_of"]).days
    issues = []
    if abs(fee_difference_bps) > FEE_DIFFERENCE_TOLERANCE_BPS:
        issues.append("Expense components differ from reported total")
    if record_age_days > MAX_RECORD_AGE_DAYS:
        issues.append("Source date is older than review window")
    if fund["benchmark_1y_pct"] is None:
        issues.append("One-year benchmark return unavailable")
    if fund["benchmark_3y_ann_pct"] is None:
        issues.append("Three-year benchmark return unavailable")

    premium_discount = None
    if fund["vehicle"] == "Closed-End Fund":
        nav = fund["nav_per_share_usd"]
        price = fund["market_price_usd"]
        if nav is None or price is None or nav <= 0 or price <= 0:
            issues.append("Closed-end fund NAV / market-price data incomplete")
        else:
            premium_discount = price / nav - 1

    alpha1 = None if fund["benchmark_1y_pct"] is None else fund["return_1y_pct"] - fund["benchmark_1y_pct"]
    alpha3 = None if fund["benchmark_3y_ann_pct"] is None else fund["return_3y_ann_pct"] - fund["benchmark_3y_ann_pct"]
    return {
        "fund_id": fund["fund_id"], "fund_name": fund["fund_name"],
        "peer_group": fund["peer_group"], "vehicle": fund["vehicle"],
        "reported_fee_pct": expense,
        "fee_component_total_pct": component_total,
        "fee_difference_bps": fee_difference_bps,
        "peer_average_fee_pct": peers[fund["peer_group"]]["average_expense_ratio_pct"],
        "fee_minus_peer_bps": basis_points(expense - peers[fund["peer_group"]]["average_expense_ratio_pct"]),
        "return_1y_pct": fund["return_1y_pct"],
        "benchmark_1y_pct": fund["benchmark_1y_pct"],
        "excess_return_1y_pp": percentage_points(alpha1),
        "excess_return_3y_pp": percentage_points(alpha3),
        "cef_premium_discount_pct": premium_discount,
        "record_age_days": record_age_days,
        "control_status": "REVIEW" if issues else "CLEAR",
        "issues": issues,
    }


def evaluate_all(funds: list[dict], review_date: date = REVIEW_DATE) -> tuple[list[dict], dict[str, dict]]:
    peers = calculate_peer_stats(funds)
    return [evaluate_fund(f, peers, review_date) for f in funds], peers


def number_or_blank(value: float | None, decimals: int = 4) -> str:
    return "" if value is None else f"{value:.{decimals}f}"


def write_outputs(results: list[dict], peers: dict[str, dict], output: Path = OUT) -> None:
    output.mkdir(parents=True, exist_ok=True)
    columns = [
        "fund_id", "fund_name", "peer_group", "vehicle", "reported_fee_pct",
        "fee_component_total_pct", "fee_difference_bps", "peer_average_fee_pct",
        "fee_minus_peer_bps", "return_1y_pct", "benchmark_1y_pct",
        "excess_return_1y_pp", "excess_return_3y_pp", "cef_premium_discount_pct",
        "record_age_days", "control_status",
    ]
    with (output / "peer_comparison.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in results:
            writer.writerow({key: number_or_blank(row[key], 5) if isinstance(row[key], float) else (row[key] if row[key] is not None else "") for key in columns})
    with (output / "review_log.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fund_id", "peer_group", "control", "status", "next_step"])
        for row in results:
            for issue in row["issues"]:
                writer.writerow([row["fund_id"], row["peer_group"], issue, "OPEN", "Confirm source record and document correction"])

    review_count = sum(r["control_status"] == "REVIEW" for r in results)
    line = [
        "# Fund Peer Analysis | Review Summary", "",
        "**Review date:** 30 September 2026  ",
        f"**Coverage:** {len(results)} fund record{'s' if len(results) != 1 else ''} across {len(peers)} investment peer group{'s' if len(peers) != 1 else ''}  ",
        "**Data:** Constructed fund-level inputs for a reproducible comparative analysis", "",
        "## Review overview", "",
        f"- {len(results)} records assessed; {review_count} funds have data-quality items requiring review.",
        "- Fees shown as annual expense ratios, expressed relative to net assets.",
        "- Excess returns are fund return minus the corresponding benchmark return, in percentage points.",
        "- Closed-end fund premium/discount compares sample market price to NAV per share, separately from performance.",
        "", "## Peer groups", "",
        "| Peer group | Funds | Average expense ratio | Median expense ratio | Complete 1Y comparisons |",
        "|---|---:|---:|---:|---:|",
    ]
    for key in sorted(peers):
        p = peers[key]
        line.append(f"| {key} | {p['count']} | {p['average_expense_ratio_pct']:.2%} | {p['median_expense_ratio_pct']:.2%} | {p['valid_1y_comparisons']}/{p['count']} |")
    line.extend(["", "## Items for follow-up", ""])
    for row in results:
        if row["issues"]:
            line.append(f"- **{row['fund_id']}** ({row['fund_name']}): " + "; ".join(row["issues"]) + ".")
    line.extend(["", "## Interpretation", "",
        "The lower-fee vehicles in this set are generally index-oriented. That is a feature of these example records, not evidence that vehicle structure determines fee levels.",
        "Compare results only within a stated investment peer group. A one-year relative return and a three-year annualised relative return describe different horizons.",
        "Review status means source information needs checking; it is not a judgment on fund quality.",
        "", "## Methodology", "",
        "See `docs/methodology.md` for calculations, exclusions and research references.", "",
    ])
    (output / "peer_review_summary.md").write_text("\n".join(line), encoding="utf-8")


def main() -> None:
    funds = load_funds()
    results, peers = evaluate_all(funds)
    write_outputs(results, peers)
    print(f"Analysed {len(results)} funds across {len(peers)} peer groups")
    print(f"Review status: {sum(x['control_status']=='REVIEW' for x in results)} funds")


if __name__ == "__main__":
    main()
