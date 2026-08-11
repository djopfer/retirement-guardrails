# Retirement Guardrails

Python historical backtesting engine + Google Sheets front end for dynamic retirement spending guardrails.

## Calculates
- 90% target/base spending
- 70% lower portfolio guardrail
- 100% upper portfolio guardrail

## Layout
- `src/engine.py` calculation engine
- `src/api.py` FastAPI wrapper
- `data/historical_returns.csv` normalized history
- `tests/test_engine.py` regression tests
- `google_sheets/Code.gs` Google Sheets connector
- `google_sheets/Google_Sheets_Interface.xlsx` importable Sheet UI
- `docs/METHODOLOGY.md` assumptions/data notes

## Validated baseline
$1,000,000 / 30 years / 75% US equity / 25% 10Y Treasury / 0.10% expense:
- $40,000 spending: 65/69 success = 94.2%
- 90% target spending: $42,713 (63/69 = 91.3%)
- lower guardrail: $794,571
- upper guardrail: $1,135,916

FIRECalc comparison supplied by user at $42,713: 92.1% success; lower benchmark $807,474 at 70.6%; upper $1,188,253 at 100%.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn src.api:app --reload
```

## Google Sheets
1. Import `Google_Sheets_Interface.xlsx` into Google Sheets.
2. Deploy this API (Cloud Run is a good fit).
3. Put API root URL in `Config!B2`.
4. Extensions -> Apps Script -> paste `google_sheets/Code.gs`.
5. Reload and use Guardrails -> Calculate.

GitHub stores/version-controls the code; the Python API still needs an execution host. GitHub Actions can run tests and later automate deployment.
