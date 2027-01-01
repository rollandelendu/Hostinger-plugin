# Rolland's $1 Million Year (dashboard)

Live page: https://claude.ai/artifact/14Uv4fYRHScyCSZ8PM63G9 (slug 007c6f39-43c2-4c93-9e8f-acd2b452dc3e)

- `index.html`: the page. It holds no plan data, so the goal planner app can reuse it with another person's plan.
- Saved data is in the artifact's db: `plan/main` (streams, products, prices, monthly goals), `sales/*`, `tasks/*`. Change prices or goals with `db_write` on `plan/main`; read it first and never reseed over live data.
- `months.py` splits the yearly numbers into months that match the plan doc's quarters. `seed.py` built the first data from `../build.py`.
- `test/dash.js`: Playwright check with a fake db (logging, undo, carry-over, phone width).
- The heading is `name` in `plan/main`, so each person's copy shows their own name. Set the artifact title to match.
