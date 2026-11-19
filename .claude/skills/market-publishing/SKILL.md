---
name: market-publishing
description: Create a product in the Shopify store with markup pricing and publish it ONLY to the right regional market catalogs (US stock -> US market, EU stock -> EU/Czechia markets). Use after sourcing, or when asked to publish/list a product by region.
---

# Market publishing

Store: see `dropship/config.json`. Geo-visibility is done with **Shopify Markets catalogs**: a product that is not published to a market's catalog is not shown or sellable in that market. Market catalog IDs are in config (`regions.*.market_catalog_ids`).

## Steps per candidate
1. Price: `python3 dropship/pricing.py <cost_usd> <shipping_usd>` per variant. Never publish if profit <= 0.
2. Create the product with `create-product` as **DRAFT** first: title, descriptionHtml, images (public https URLs), variants with `sku = cj-<pid>-<vid>`, `inventoryItem.tracked=true`, tags: `cj`, `cj-<pid>`, region tag (`wh-us` / `wh-eu`), vendor `CJ`.
3. Set inventory with `set-inventory` to the supplier stock for that region (cap at e.g. 50).
4. Publish to catalogs via GraphQL (load `use_skill admin-graphql` first, check `graphql_schema` for `publishablePublish` and the `Catalog.publication` field):
   - query the catalog's `publication { id }` for each catalog ID of the product's region(s)
   - `publishablePublish(id: <productGid>, input: [{publicationId: ...}])` for ONLY those publications
   - Do NOT publish to the Online Store channel catalog / other channel catalogs unless it is only reachable through market catalogs; verify afterwards (step 6).
5. Set status ACTIVE (`update-product`) only after step 4 succeeded. If `publish_status` in config is DRAFT, leave draft.
6. Verify: query the product's `resourcePublications` / `publishedOnPublication(publicationId)` for each catalog: expected region catalogs = true, all others (incl. other region) = false. Report any mismatch as a failure, set product back to DRAFT.

## Rules
- US-only product: only the United States catalog. EU product: European Union + Czechia catalogs. Both-stock product: all three.
- Prices are in store currency (CZK); Markets converts for US/EU buyers. Check market currency settings if the user wants fixed USD/EUR prices.
- Shipping rates per market must exist in Shopify settings (Settings -> Shipping); tell the user if a market has none.
- Never delete or overwrite existing products; only create new ones or update ones tagged `cj`.
