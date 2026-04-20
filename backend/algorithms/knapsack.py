"""What to buy when the budget does not stretch to everything.

Each item has a price and a score for how much it is wanted (1 to 5). The aim is the highest total score within
the budget.
"""


def whole_items(items, budget):
    """0/1 knapsack with dynamic programming over the score, O(items × total score). Always optimal."""
    # cheapest[score] is the lowest cost of reaching exactly that score, and which items it takes
    cheapest = {0: (0, ())}
    for index, item in enumerate(items):
        for score, (cost, chosen) in list(cheapest.items()):
            new_score, new_cost = score + item["want"], cost + item["price"]
            if new_cost <= budget and new_cost < cheapest.get(new_score, (float("inf"),))[0]:
                # `items` before `index` only, because the list above was copied before this item was considered
                cheapest[new_score] = (new_cost, (*chosen, index))
    score = max(cheapest)
    cost, chosen = cheapest[score]
    return {"chosen": [items[i]["name"] for i in chosen], "score": score, "cost": cost, "left": budget - cost}


def fractional_items(items, budget):
    """Fractional knapsack, greedy by score per rupee, O(n log n).

    Nobody sells 0.4 of a kettle, so this is not a shopping list. It is the ceiling: no choice of whole items can
    score higher.
    """
    left, score, steps = budget, 0.0, []
    for item in sorted(items, key=lambda item: item["price"] / item["want"]):
        share = min(1.0, left / item["price"]) if item["price"] else 1.0
        if share <= 0:
            break
        score += share * item["want"]
        left -= share * item["price"]
        steps.append({"name": item["name"], "share": round(share, 3)})
    return {"score": round(score, 2), "steps": steps}
