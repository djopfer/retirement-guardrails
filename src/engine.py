import math
from typing import Dict, List, Tuple
import pandas as pd

DEFAULT_ASSET_COLUMNS = [
    "US_Equity", "US_Small_Cap", "T_Bill", "US_10Y_Treasury",
    "Baa_Corporate_Bond", "Real_Estate", "Gold", "International_Equity",
]

def load_history(csv_path: str) -> pd.DataFrame:
    hist = pd.read_csv(csv_path)
    hist["Year"] = pd.to_numeric(hist["Year"], errors="raise").astype(int)
    return hist.sort_values("Year").reset_index(drop=True)

def validate_allocation(allocation: Dict[str, float], asset_columns: List[str]) -> None:
    if not allocation:
        raise ValueError("Allocation cannot be empty.")
    unknown = [k for k in allocation if k not in asset_columns]
    if unknown:
        raise ValueError(f"Unsupported asset classes: {unknown}")
    total = sum(allocation.values())
    if abs(total - 1.0) > 1e-8:
        raise ValueError(f"Allocation must sum to 1.0; got {total:.8f}")
    if any(v < 0 for v in allocation.values()):
        raise ValueError("Negative allocations are not supported.")

def valid_start_years(hist, years, allocation, asset_columns=DEFAULT_ASSET_COLUMNS):
    validate_allocation(allocation, asset_columns)
    last_start = int(hist["Year"].max()) - years + 1
    required = list(allocation.keys()) + ["Inflation"]
    starts = []
    for year in hist.loc[hist["Year"] <= last_start, "Year"].astype(int):
        seq = hist[hist["Year"] >= year].head(years)
        if len(seq) == years and not seq[required].isna().any().any():
            starts.append(year)
    return starts

def simulate_sequence(hist, start_year, portfolio, spending, years, allocation,
                      expense_ratio=0.001, asset_columns=DEFAULT_ASSET_COLUMNS):
    validate_allocation(allocation, asset_columns)
    seq = hist[hist["Year"] >= start_year].head(years)
    if len(seq) < years:
        return {"success": False, "ending_balance": 0.0, "failure_year": None}
    required = list(allocation.keys()) + ["Inflation"]
    if seq[required].isna().any().any():
        return {"success": False, "ending_balance": 0.0, "failure_year": None}
    balance = float(portfolio)
    annual_spending = float(spending)
    for _, row in seq.iterrows():
        balance -= annual_spending
        if balance <= 0:
            return {"success": False, "ending_balance": 0.0, "failure_year": int(row["Year"])}
        annual_return = sum(allocation[a] * float(row[a]) for a in allocation) - expense_ratio
        balance *= 1.0 + annual_return
        annual_spending *= 1.0 + float(row["Inflation"])
    return {"success": True, "ending_balance": balance, "failure_year": None}

def historical_success_rate(hist, portfolio, spending, years, allocation,
                            expense_ratio=0.001, asset_columns=DEFAULT_ASSET_COLUMNS):
    starts = valid_start_years(hist, years, allocation, asset_columns)
    outcomes = [simulate_sequence(hist, y, portfolio, spending, years, allocation,
                                  expense_ratio, asset_columns) for y in starts]
    successes = sum(o["success"] for o in outcomes)
    return successes / len(outcomes), successes, len(outcomes), starts, outcomes

def spending_for_target_success(hist, portfolio, years, allocation, target_success=0.90,
                                expense_ratio=0.001, asset_columns=DEFAULT_ASSET_COLUMNS):
    low, high = 0.0, portfolio / max(years, 1) * 3.0
    while historical_success_rate(hist, portfolio, high, years, allocation,
                                  expense_ratio, asset_columns)[0] >= target_success:
        high *= 1.5
    while high - low > 0.01:
        mid = (low + high) / 2.0
        rate = historical_success_rate(hist, portfolio, mid, years, allocation,
                                       expense_ratio, asset_columns)[0]
        if rate >= target_success:
            low = mid
        else:
            high = mid
    spending = math.floor(low)
    while historical_success_rate(hist, portfolio, spending + 1, years, allocation,
                                  expense_ratio, asset_columns)[0] >= target_success:
        spending += 1
    rate, successes, total, _, _ = historical_success_rate(
        hist, portfolio, spending, years, allocation, expense_ratio, asset_columns)
    return {"spending": spending, "success_rate": rate, "successful_sequences": successes,
            "failed_sequences": total - successes, "total_sequences": total}

def portfolio_for_target_success(hist, spending, years, allocation, target_success,
                                 expense_ratio=0.001, asset_columns=DEFAULT_ASSET_COLUMNS):
    low, high = 0.0, spending * years * 2.0
    while historical_success_rate(hist, high, spending, years, allocation,
                                  expense_ratio, asset_columns)[0] < target_success:
        high *= 1.5
    while high - low > 1.0:
        mid = (low + high) / 2.0
        rate = historical_success_rate(hist, mid, spending, years, allocation,
                                       expense_ratio, asset_columns)[0]
        if rate >= target_success:
            high = mid
        else:
            low = mid
    portfolio = math.ceil(high)
    while portfolio > 0 and historical_success_rate(
        hist, portfolio - 1, spending, years, allocation, expense_ratio, asset_columns
    )[0] >= target_success:
        portfolio -= 1
    rate, successes, total, _, _ = historical_success_rate(
        hist, portfolio, spending, years, allocation, expense_ratio, asset_columns)
    return {"portfolio": portfolio, "success_rate": rate, "successful_sequences": successes,
            "failed_sequences": total - successes, "total_sequences": total}

def guardrail_snapshot(hist, portfolio, years, allocation, target_success=0.90,
                       lower_success=0.70, upper_success=1.00, expense_ratio=0.001,
                       asset_columns=DEFAULT_ASSET_COLUMNS):
    base = spending_for_target_success(hist, portfolio, years, allocation, target_success,
                                       expense_ratio, asset_columns)
    lower = portfolio_for_target_success(hist, base["spending"], years, allocation,
                                         lower_success, expense_ratio, asset_columns)
    upper = portfolio_for_target_success(hist, base["spending"], years, allocation,
                                         upper_success, expense_ratio, asset_columns)
    return {
        "portfolio": portfolio, "years_remaining": years, "allocation": allocation,
        "base_spending": base["spending"], "base_success_rate": base["success_rate"],
        "lower_guardrail": lower["portfolio"], "lower_success_rate": lower["success_rate"],
        "upper_guardrail": upper["portfolio"], "upper_success_rate": upper["success_rate"],
        "historical_sequences": base["total_sequences"],
    }
