import http.client
import json
import threading
from http.server import ThreadingHTTPServer

import pytest

from sample import BASKET, SHOPS
from server import Handler


@pytest.fixture(scope="module")
def ask():
    Handler.log_message = lambda *args: None
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def request(method, path, body=None):
        connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=10)
        connection.request(method, path, body if isinstance(body, (bytes, type(None))) else json.dumps(body))
        response = connection.getresponse()
        text = response.read()
        connection.close()
        return response.status, json.loads(text) if "json" in response.headers["Content-Type"] else text.decode()

    yield request
    server.shutdown()


def basket(**changes):
    return {"shops": SHOPS, "items": BASKET, **changes}


def test_the_page_and_the_sample(ask):
    assert ask("GET", "/")[0] == 200
    assert ask("GET", "/app.js")[0] == 200
    status, sample = ask("GET", "/api/sample")
    assert status == 200 and len(sample["items"]) == len(BASKET)


@pytest.mark.parametrize("path", ["/../backend/server.py", "/..%2fDockerfile", "/backend/sample.py", "/api/imgproxy?url=http://127.0.0.1/", "/app.css/"])
def test_nothing_else_is_served(ask, path):
    assert ask("GET", path)[0] == 404


def test_a_full_answer(ask):
    status, answer = ask("POST", "/api/optimize", basket(budget=1500))
    assert status == 200
    assert answer["best"]["total"] == sum(order["total"] for order in answer["best"]["orders"])
    assert answer["best"]["total"] < answer["greedy"]["total"]
    assert sum(len(order["items"]) for order in answer["best"]["orders"]) == len(BASKET)
    assert answer["search"]["branches"] < answer["search"]["combinations"]
    assert answer["trip"]["order"][0] == answer["trip"]["order"][-1] == 0
    assert answer["budget"]["whole"]["cost"] <= 1500
    assert ask("POST", "/api/optimize", basket())[1]["budget"] is None


@pytest.mark.parametrize("body, message", [
    (b"not json", "not valid JSON"),
    ([], "shops and the items"),
    (basket(items=[]), "1 to 30 items"),
    (basket(items=[{"name": "Pen", "prices": {"amazon": -5}}]), "price of Pen at Amazon"),
    (basket(items=[{"name": "Pen", "prices": {"amazon": "12"}}]), "price of Pen at Amazon"),
    (basket(items=[{"name": " ", "prices": {"amazon": 5}}]), "needs a name"),
    (basket(items=[{"name": "Pen", "prices": {}}]), "at least one shop"),
    (basket(shops={"corner shop": {"fee": 1, "free_from": 1}}), "does not know"),
    (basket(budget=0), "budget"),
])
def test_problems_are_explained(ask, body, message):
    status, answer = ask("POST", "/api/optimize", body)
    assert status == 400 and message in answer["error"]


def test_too_large(ask):
    assert ask("POST", "/api/optimize", b"x" * 70_000)[0] == 400
