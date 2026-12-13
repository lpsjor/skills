class Cart:
    def __init__(self) -> None:
        self.items = []

    def add(self, name: str, price_cents: int, qty: int) -> None:
        self.items.append((name, price_cents, qty))

    def total(self) -> int:
        return sum(price_cents * qty for _, price_cents, qty in self.items)

    def describe(self) -> str:
        return ", ".join(f"{name} x{price_cents}" for name, price_cents, _ in self.items)

    def total_after_discount(self, discount_pct: int) -> int:
        if not 0 <= discount_pct <= 100:
            raise ValueError("discount_pct must be between 0 and 100")
        return self.total() * (100 - discount_pct) // 100
