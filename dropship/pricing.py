#!/usr/bin/env python3
"""Compute retail price in store currency from supplier cost (USD).
Usage: python3 dropship/pricing.py <cost_usd> [shipping_usd]
Rule: price = max(cost*multiplier, cost+min_profit), converted, then snapped to .99 ending.
"""
import json, math, sys, os

cfg = json.load(open(os.path.join(os.path.dirname(__file__), "config.json")))


def retail(cost_usd, shipping_usd=0.0):
    p = cfg["pricing"]
    base = cost_usd + (shipping_usd if p["include_shipping_in_cost"] else 0)
    usd = max(base * p["markup_multiplier"], base + p["min_profit_usd"])
    local = usd * cfg["usd_to_store_currency"]
    price = math.floor(local) + p["price_ending"]
    profit_local = price - base * cfg["usd_to_store_currency"]
    return round(price, 2), round(profit_local, 2)


if __name__ == "__main__":
    c = float(sys.argv[1]); s = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    price, profit = retail(c, s)
    print(json.dumps({"price": price, "profit": profit, "currency": cfg["store_currency"]}))
