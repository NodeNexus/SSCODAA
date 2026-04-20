"""Every algorithm is compared with a slow but obviously correct answer on random inputs."""

import itertools
import random

import pytest

from algorithms.knapsack import fractional_items, whole_items
from algorithms.merge_sort import merge_sort
from algorithms.routes import cheapest_network, distance_km, distance_table, shortest_round_trip
from algorithms.split import bill, exact_split, greedy_split, single_shop
from sample import BASKET, SHOPS


def random_basket(rng):
    shops = {name: {"fee": rng.choice([0, 25, 40, 99]), "free_from": rng.choice([0, 300, 500, 999])} for name in "abcd"[:rng.randint(1, 4)]}
    items = []
    for number in range(rng.randint(1, 6)):
        sold_at = rng.sample(list(shops), rng.randint(1, len(shops)))
        items.append({"name": f"item {number}", "prices": {shop: rng.randint(50, 400) for shop in sold_at}})
    return items, shops


@pytest.mark.parametrize("seed", range(300))
def test_exact_split_matches_trying_everything(seed):
    items, shops = random_basket(random.Random(seed))
    lowest = min(bill(items, shops, choice)["total"] for choice in itertools.product(*(item["prices"] for item in items)))
    choice, _ = exact_split(items, shops)
    assert bill(items, shops, choice)["total"] == lowest
    assert lowest <= bill(items, shops, greedy_split(items, shops))["total"]


def test_greedy_is_not_always_the_cheapest():
    shops = {"a": {"fee": 40, "free_from": 500}, "b": {"fee": 40, "free_from": 500}}
    items = [{"name": "lamp", "prices": {"a": 300, "b": 305}}, {"name": "mug", "prices": {"a": 210, "b": 200}}]
    assert bill(items, shops, greedy_split(items, shops))["total"] == 580  # 300 + 40 and 200 + 40
    assert bill(items, shops, exact_split(items, shops)[0])["total"] == 505  # everything from b, delivered free


def test_the_sample_basket_shows_that_difference():
    greedy = bill(BASKET, SHOPS, greedy_split(BASKET, SHOPS))["total"]
    choice, branches = exact_split(BASKET, SHOPS)
    assert bill(BASKET, SHOPS, choice)["total"] < greedy
    assert branches < 5_000


def test_thirty_items_are_quick():
    rng = random.Random(7)
    items = [{"name": str(i), "prices": {shop: rng.randint(100, 900) for shop in SHOPS}} for i in range(30)]
    _, branches = exact_split(items, SHOPS)
    assert branches < 200_000
    with pytest.raises(ValueError):
        exact_split(items * 2, SHOPS)


def test_single_shop():
    assert single_shop(BASKET, SHOPS)["shop"] in SHOPS
    assert single_shop([{"name": "x", "prices": {"amazon": 5}}, {"name": "y", "prices": {"myntra": 5}}], SHOPS) is None


@pytest.mark.parametrize("seed", range(100))
def test_knapsack_matches_trying_everything(seed):
    rng = random.Random(seed)
    items = [{"name": str(i), "price": rng.randint(10, 300), "want": rng.randint(1, 5)} for i in range(rng.randint(1, 8))]
    budget = rng.randint(1, 900)
    best = max(
        sum(item["want"] for item in chosen)
        for size in range(len(items) + 1) for chosen in itertools.combinations(items, size)
        if sum(item["price"] for item in chosen) <= budget
    )
    result = whole_items(items, budget)
    assert result["score"] == best
    assert result["cost"] == sum(item["price"] for item in items if item["name"] in result["chosen"]) <= budget
    assert fractional_items(items, budget)["score"] >= best - 1e-9


@pytest.mark.parametrize("seed", range(60))
def test_merge_sort_matches_sorted(seed):
    rng = random.Random(seed)
    values = [(rng.randint(0, 9), i) for i in range(rng.randint(0, 40))]
    for reverse in (False, True):
        result = merge_sort(values, key=lambda pair: pair[0], reverse=reverse)
        assert result["items"] == sorted(values, key=lambda pair: pair[0], reverse=reverse)
    assert result["comparisons"] <= len(values) * max(1, len(values).bit_length())


@pytest.mark.parametrize("seed", range(40))
def test_routes_match_trying_everything(seed):
    rng = random.Random(seed)
    places = [{"lat": rng.uniform(8, 35), "lon": rng.uniform(68, 97)} for _ in range(rng.randint(1, 6))]
    table = distance_table(places)
    rest = range(1, len(places))
    shortest = min(sum(table[a][b] for a, b in itertools.pairwise((0, *order, 0))) for order in itertools.permutations(rest))
    trip = shortest_round_trip(table)
    assert trip["distance"] == shortest == sum(table[a][b] for a, b in itertools.pairwise(trip["order"]))
    assert sorted(trip["order"][:-1]) == list(range(len(places)))

    edges = list(itertools.combinations(range(len(places)), 2))

    def connected(chosen):
        reached = {0}
        for _ in places:
            reached |= {b for a, b in chosen if a in reached} | {a for a, b in chosen if b in reached}
        return len(reached) == len(places)

    lightest = min(sum(table[a][b] for a, b in chosen) for chosen in itertools.combinations(edges, len(places) - 1) if connected(chosen))
    assert cheapest_network(table)["distance"] == lightest


def test_distance_between_known_cities():
    # Mumbai to New Delhi is about 1,150 km in a straight line
    assert 1130 < distance_km(SHOPS["amazon"], SHOPS["snapdeal"]) < 1170
