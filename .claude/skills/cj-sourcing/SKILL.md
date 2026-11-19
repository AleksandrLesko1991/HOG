---
name: cj-sourcing
description: Find dropshipping products on CJ Dropshipping (and later other suppliers), check per-warehouse stock (US vs EU), and return vetted candidates with cost. Use when asked to find/source new products for the store.
---

# CJ sourcing

Requires env var `CJ_API_KEY` (CJ account -> Authorization -> API key). If missing, ask the user to add it via request_credential / environment secrets. Never print or commit the key.

## Steps
1. Read `dropship/config.json` (`sourcing`, `regions`).
2. For each keyword: `python3 .claude/skills/cj-sourcing/scripts/cj.py search "<keyword>"`.
3. For every candidate pid run `... cj.py stock <pid>` and `... cj.py product <pid>`.
4. Classify by **warehouse country code** in the stock response:
   - code in `regions.US.warehouse_countries` with quantity >= `min_stock_per_warehouse` -> region `US`
   - code in `regions.EU.warehouse_countries` with quantity >= threshold -> region `EU`
   - CN-only stock -> skip (not sold by this store; ask user if they want a CN/global market).
   - Both US and EU stock -> candidate for both regions (publish to both catalogs).
5. Drop: cost outside `min_cost_usd..max_cost_usd`, no images, no description, duplicates of products already in Shopify (`search_products` by `sku:` or tag `cj-<pid>`), brand/trademark names (Nike, Disney, Apple...), batteries/liquids/weapons/medical or other restricted items.
6. Return at most `max_products_per_run` candidates as JSON: pid, title, description, images, variants (sku, cost_usd), shipping_usd to the region, regions[].

## Adding suppliers later
Create a sibling skill (e.g. `autods-sourcing`, `spocket-sourcing`) that outputs the **same candidate JSON**; add its name to `suppliers` in config. The autopilot and publishing skills do not change.

## Caveat
CJ endpoint parameters can change; if a call fails verify against https://developers.cjdropshipping.com/en/api/api2/ . Token endpoint is rate limited, the script caches the token.
