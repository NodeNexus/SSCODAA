"""Merge sort (divide and conquer), O(n log n) time and O(n) extra space."""


def merge_sort(items, key, reverse=False):
    """Returns the items in order, the number of comparisons and the merges that produced them.

    The order is stable: items with equal keys keep the order they came in.
    """
    merges = []

    def in_order(a, b):
        return a >= b if reverse else a <= b

    def merge(left, right):
        merged, i, j, comparisons = [], 0, 0, 0
        while i < len(left) and j < len(right):
            comparisons += 1
            if in_order(key(left[i]), key(right[j])):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        merges.append({"left": len(left), "right": len(right), "comparisons": comparisons})
        return merged + left[i:] + right[j:]

    def sort(part):
        if len(part) <= 1:
            return part
        middle = len(part) // 2
        return merge(sort(part[:middle]), sort(part[middle:]))

    ordered = sort(list(items))
    return {"items": ordered, "comparisons": sum(m["comparisons"] for m in merges), "merges": merges}
