"""Which shop should each item come from?

Every item has a price at some of the shops. Every shop charges one delivery fee per order, and waives it once the
order is large enough. That fee ties the items together, so taking the cheapest shop for each item on its own
(the greedy choice) is quick but not always the cheapest basket.
"""

MAX_ITEMS = 30


def bill(items, shops, choice):
    """The cost of buying item i from shop choice[i], split by shop."""
    orders = {}
    for item, shop in zip(items, choice):
        order = orders.setdefault(shop, {"shop": shop, "items": [], "goods": 0})
        order["items"].append({"name": item["name"], "price": item["prices"][shop]})
        order["goods"] += item["prices"][shop]
    for shop, order in orders.items():
        order["delivery"] = delivery(shops[shop], order["goods"])
        order["total"] = order["goods"] + order["delivery"]
    listed = [orders[shop] for shop in shops if shop in orders]
    return {
        "orders": listed,
        "goods": sum(order["goods"] for order in listed),
        "delivery": sum(order["delivery"] for order in listed),
        "total": sum(order["total"] for order in listed),
    }


def delivery(shop, goods):
    return 0 if goods == 0 or goods >= shop["free_from"] else shop["fee"]


def greedy_split(items, shops):
    """The cheapest shop for each item on its own. O(items × shops)."""
    return [min(item["prices"], key=lambda shop: (item["prices"][shop], list(shops).index(shop))) for item in items]


def exact_split(items, shops):
    """The cheapest basket of all, found with branch and bound.

    The search walks through the items and tries every shop for each one. It gives up on a branch as soon as the
    goods chosen so far, plus the lowest possible price of everything left, reach the best basket already found.
    It also remembers the cheapest way to reach each state. For the items still to come, a state is only the amount
    spent at each shop, counted up to the point where delivery becomes free.

    Returns the choice for each item and the number of branches looked at.
    """
    if len(items) > MAX_ITEMS:
        raise ValueError(f"The exact search handles up to {MAX_ITEMS} items.")
    names = list(shops)
    # Items with the widest price differences first: a bad choice there is noticed early
    order = sorted(range(len(items)), key=lambda i: min(items[i]["prices"].values()) - max(items[i]["prices"].values()))
    lowest_left = [0] * (len(items) + 1)
    for depth in range(len(items) - 1, -1, -1):
        lowest_left[depth] = lowest_left[depth + 1] + min(items[order[depth]]["prices"].values())

    best = greedy_split(items, shops)
    best_cost = bill(items, shops, best)["total"]
    choice = [None] * len(items)
    spent = dict.fromkeys(names, 0)
    seen = {}
    branches = 0

    def search(depth, goods):
        nonlocal best, best_cost, branches
        branches += 1
        if goods + lowest_left[depth] >= best_cost:
            return
        if depth == len(items):
            total = goods + sum(delivery(shops[name], spent[name]) for name in names)
            if total < best_cost:
                best, best_cost = list(choice), total
            return
        state = (depth, *(min(spent[name], shops[name]["free_from"]) for name in names))
        if seen.get(state, float("inf")) <= goods:
            return
        seen[state] = goods

        index = order[depth]
        for shop, price in sorted(items[index]["prices"].items(), key=lambda pair: pair[1]):
            choice[index] = shop
            spent[shop] += price
            search(depth + 1, goods + price)
            spent[shop] -= price

    search(0, 0)
    return best, branches


def single_shop(items, shops):
    """The cheapest shop that sells everything, or None if there is no such shop."""
    totals = {
        shop: bill(items, shops, [shop] * len(items))["total"]
        for shop in shops if all(shop in item["prices"] for item in items)
    }
    if not totals:
        return None
    shop = min(totals, key=totals.get)
    return {"shop": shop, "total": totals[shop]}
