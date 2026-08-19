"""Smart Shopping Cart Optimizer: serves the page and one API. Needs only Python's standard library.

    python backend/server.py        then open http://127.0.0.1:5000
"""

import json
import os
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from algorithms.knapsack import fractional_items, whole_items
from algorithms.merge_sort import merge_sort
from algorithms.routes import cheapest_network, distance_table, shortest_round_trip
from algorithms.split import MAX_ITEMS, bill, exact_split, greedy_split, single_shop
from sample import BASKET, SHOPS

FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
FILES = {"/": "index.html", "/app.css": "app.css", "/app.js": "app.js"}
MAX_BODY = 64 * 1024
MAX_SHOPS = 8


class BadRequest(ValueError):
    """The visitor sent something that cannot be worked out. The message is shown on the page."""


def whole_number(value, what, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != int(value) or not low <= value <= high:
        raise BadRequest(f"{what} must be a whole number from {low} to {high}.")
    return int(value)


def read_basket(data):
    """Checks the visitor's shops and items, and returns clean copies."""
    if not isinstance(data, dict) or not isinstance(data.get("shops"), dict) or not isinstance(data.get("items"), list):
        raise BadRequest("Send the shops and the items.")
    if not 1 <= len(data["shops"]) <= MAX_SHOPS:
        raise BadRequest(f"Use 1 to {MAX_SHOPS} shops.")
    if not 1 <= len(data["items"]) <= MAX_ITEMS:
        raise BadRequest(f"Add 1 to {MAX_ITEMS} items.")

    shops = {}
    for key, shop in data["shops"].items():
        known = SHOPS.get(key)
        if not known or not isinstance(shop, dict):
            raise BadRequest("There is a shop here that this page does not know.")
        shops[key] = {
            **known,
            "fee": whole_number(shop.get("fee"), f"The delivery fee of {known['name']}", 0, 10_000),
            "free_from": whole_number(shop.get("free_from"), f"The free delivery limit of {known['name']}", 0, 1_000_000),
        }

    items = []
    for item in data["items"]:
        if not isinstance(item, dict) or not isinstance(item.get("prices"), dict):
            raise BadRequest("One of the items is incomplete.")
        name = re.sub(r"\s+", " ", str(item.get("name") or "")).strip()[:80]
        if not name:
            raise BadRequest("Every item needs a name.")
        prices = {
            shop: whole_number(price, f"The price of {name} at {shops[shop]['name']}", 1, 10_000_000)
            for shop, price in item["prices"].items() if shop in shops and price is not None
        }
        if not prices:
            raise BadRequest(f"{name} needs a price in at least one shop.")
        items.append({"name": name, "want": whole_number(item.get("want", 3), f"The score of {name}", 1, 5), "prices": prices})
    return shops, items


def optimise(data):
    """Everything the page shows about one basket."""
    shops, items = read_basket(data)
    budget = data.get("budget")
    greedy = bill(items, shops, greedy_split(items, shops))
    choice, branches = exact_split(items, shops)
    exact = bill(items, shops, choice)

    cheapest = [{"name": item["name"], "want": item["want"], "price": min(item["prices"].values())} for item in items]
    ranked = merge_sort(cheapest, key=lambda item: item["price"] / item["want"])

    warehouses = [shops[order["shop"]] for order in exact["orders"]]
    table = distance_table(warehouses)
    result = {
        "best": exact,
        "greedy": greedy,
        "single": single_shop(items, shops),
        "search": {"branches": branches, "combinations": combinations(items)},
        "ranking": {"items": [item["name"] for item in ranked["items"]], "comparisons": ranked["comparisons"], "merges": ranked["merges"]},
        "warehouses": [{"name": shop["name"], "city": shop["city"], "lat": shop["lat"], "lon": shop["lon"]} for shop in warehouses],
        "trip": shortest_round_trip(table),
        "network": cheapest_network(table),
        "budget": None,
    }
    if budget is not None:
        budget = whole_number(budget, "The budget", 1, 100_000_000)
        result["budget"] = {"amount": budget, "whole": whole_items(cheapest, budget), "ceiling": fractional_items(cheapest, budget)}
    return result


def combinations(items):
    total = 1
    for item in items:
        total *= len(item["prices"])
    return total


class Handler(SimpleHTTPRequestHandler):
    server_version = "SSCO"
    sys_version = ""

    def reply(self, status, body, content_type="application/json; charset=utf-8"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in FILES:  # a fixed list, so no other file can be requested
            name = FILES[path]
            kind = {"html": "text/html", "css": "text/css", "js": "text/javascript"}[name.rsplit(".", 1)[1]]
            return self.reply(200, (FRONTEND / name).read_bytes(), f"{kind}; charset=utf-8")
        if path == "/api/sample":
            return self.reply(200, {"shops": SHOPS, "items": BASKET})
        if path in ("/healthz", "/api/health"):
            return self.reply(200, {"status": "ok"})
        return self.reply(404, {"error": "Not found."})

    do_HEAD = do_GET

    def do_POST(self):
        if self.path.split("?")[0] != "/api/optimize":
            return self.reply(404, {"error": "Not found."})
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if not 0 < length <= MAX_BODY:
                raise BadRequest("The basket is empty or too large.")
            return self.reply(200, optimise(json.loads(self.rfile.read(length))))
        except BadRequest as problem:
            return self.reply(400, {"error": str(problem)})
        except (ValueError, UnicodeDecodeError):
            return self.reply(400, {"error": "That is not valid JSON."})


def main():
    # Only this computer can open the page, unless HOST says otherwise or the app runs on Render.
    host = os.environ.get("HOST") or ("0.0.0.0" if os.environ.get("RENDER") else "127.0.0.1")
    port = int(os.environ.get("PORT", 5000))
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Open http://{'127.0.0.1' if host == '0.0.0.0' else host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
