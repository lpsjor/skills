class Order:
    def __init__(self) -> None:
        self.items = []

    def add_item(self, name: str, price_cents: int, qty: int) -> None:
        self.items.append((name, price_cents, qty))

    def subtotal_cents(self) -> int:
        return sum(price_cents * qty for _, price_cents, qty in self.items)
