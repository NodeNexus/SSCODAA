# Smart shopping cart

Works out which shop to buy each item from, so that the whole basket costs the least, delivery included.

**[Try it in your browser](https://nodenexus.github.io/SSCODAA/)** · **[Open the live app](https://sscodaa.onrender.com)**

[![Smart shopping cart, shown in its browser demo](https://nodenexus.github.io/SSCODAA/preview.png)](https://nodenexus.github.io/SSCODAA/)

## What it does

- Finds the cheapest way to split a basket between up to eight shops, for certain and not just by trying.
- Counts delivery fees and "free from ₹499" limits, which is where taking the cheapest price for every item goes wrong.
- Shows what you would pay with that simple rule, and with everything from one shop.
- Picks the most useful items when the budget is too small for all of them.
- Plans the shortest round trip between the warehouses of the chosen shops.

## Run it

1. Get the code:
   ```bash
   git clone https://github.com/NodeNexus/SSCODAA.git
   cd SSCODAA
   python backend/server.py
   ```
2. Open <http://127.0.0.1:5000>. It needs Python 3.10 or newer and nothing else.

## The algorithms

The project began as an assignment in design and analysis of algorithms. Each one is a short file in `backend/algorithms`.

| Question | Algorithm | Why this one |
|---|---|---|
| Which shop for which item? | Branch and bound | exact; skips every branch that cannot beat the best split found so far |
| How good is the simple rule? | Greedy | the cheapest price per item, without looking at delivery |
| What fits the budget? | 0/1 knapsack | exact; the fractional version shows the upper limit |
| Which item is the best deal? | Merge sort | price per point of need, with the comparisons counted |
| How to drive to all warehouses? | Shortest round trip and minimum spanning tree | both exact, because there are never more than eight |

## How it works

The sample basket shows the point. The cheapest price for every item leads to ₹3,018, because every shop adds its delivery. One shop alone costs ₹3,078. The best split costs **₹2,950**.

## Tested

522 tests, most of them compare the exact split with trying out every combination on random baskets.

```bash
pip install -r requirements.txt
pytest
```

## Good to know

- You type in the prices. The page does not collect them from shops, and the prices in the sample are examples.
- The live app sleeps when nobody uses it and takes about half a minute to wake up.

## Licence

[MIT](LICENSE)
