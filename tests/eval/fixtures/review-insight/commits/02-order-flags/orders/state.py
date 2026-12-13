class Order:
    def __init__(self, order_id: str) -> None:
        self.order_id = order_id
        self.is_paid = False
        self.is_refunded = False
        self.is_cancelled = False

    def pay(self) -> None:
        self.is_paid = True

    def cancel(self) -> None:
        self.is_cancelled = True

    def refund(self) -> None:
        if not self.is_paid:
            raise ValueError("cannot refund unpaid order")
        self.is_refunded = True
