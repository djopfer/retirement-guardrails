# Methodology

## Policy
- Base spending: maximum initial spending with historical success >= 90%.
- Lower guardrail: minimum portfolio supporting current spending at >= 70% success.
- Upper guardrail: minimum portfolio supporting current spending at 100% success.
- At a trigger, rerun with current portfolio and current years remaining to reset spending to 90%.

## Simulation conventions
- Withdrawal at beginning of each year.
- Historical sequence order preserved.
- Spending increases by historical inflation for the following year.
- Annual rebalancing to target allocation.
- Expense ratio deducted from weighted annual return.

## Data
US assets: Damodaran annual history.
International_Equity is provisional: 1928-1996 developed ex-US proxy, 1997-2015 VGTSX, 2016-2025 Vanguard spliced benchmark.
