"""Tiny order module used as a debugging eval fixture. Contains a deliberate bug."""

_seen_skus = set()


def create_order(skus):
    """Return an order with duplicate SKUs removed."""
    items = []
    for sku in skus:
        if sku in _seen_skus:
            continue
        _seen_skus.add(sku)
        items.append(sku)
    return {"items": items}


def order_total(order, prices):
    return sum(prices[sku] for sku in order["items"])
