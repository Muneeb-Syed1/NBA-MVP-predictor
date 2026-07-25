# The MVP Model Dashboard

Interactive frontend for the NBA MVP predictor. It presents model rankings, actual voting results, rolling backtest metrics, and season-by-season candidate comparisons.

```bash
pnpm install
pnpm dev
```

The dashboard reads generated model results from `public/data.json`. From the repository root, refresh that file with:

```bash
python scripts/export_dashboard_data.py
```
