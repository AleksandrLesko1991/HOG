---
name: dropship-autopilot
description: End-to-end dropshipping run - source products from CJ (and other suppliers), add markup, publish to Shopify per region (US stock only in US, EU stock only in EU), then notify the owner. Use for "add new products", "run the store automation", or on a schedule.
---

# Dropship autopilot

Orchestrates `cj-sourcing` -> `market-publishing` -> notification.

## Run
1. Load `dropship/config.json`. Confirm `CJ_API_KEY` is set; if not, stop and ask.
2. Invoke skill `cj-sourcing` -> candidates.
3. For each candidate invoke skill `market-publishing`. Continue on single-product failure; record the error.
4. Notify the owner (Ukrainian):
   - `PushNotification`: "Додано N товарів (US: a, EU: b), помилок: c"
   - Final chat message: table with title, region, cost, price, profit, product admin link `https://admin.shopify.com/store/krillix-store/products/<id>`, plus failures and anything skipped and why.
   - Email/Telegram only if a connector exists (use SearchMcpRegistry); never claim it was sent otherwise.
5. Append the run to `dropship/runs.log` (date, pids, product GIDs).

## Guardrails
- Max `max_products_per_run` new products per run; no price changes on existing products.
- Skip, don't guess, when stock/warehouse data is missing.
- Stock/price sync of existing `cj`-tagged products (set out-of-stock items to DRAFT, recompute price when cost changes) is a separate run: `search_products tag:cj`, re-check CJ stock, update.

## Scheduling
For hands-off operation create a scheduled task (e.g. daily) that runs this skill in a fresh session; ask the user before enabling it because it publishes live products.
