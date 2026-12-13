class Ledger:
    def __init__(self) -> None:
        self._entries = []
        self._cached_total = 0

    def add(self, entry_id: str, amount_cents: int, tier: str) -> None:
        fee = fee_for_tier(tier)
        net = amount_cents - fee
        self._entries.append((entry_id, net))
        self._cached_total += net

    def remove(self, entry_id: str) -> bool:
        for idx, (eid, net) in enumerate(self._entries):
            if eid == entry_id:
                del self._entries[idx]
                self._cached_total -= net
                return True
        return False

    def total_cents(self) -> int:
        return self._cached_total


def fee_for_tier(tier: str) -> int:
    if tier == "free":
        return 0
    if tier == "starter":
        return 25
    if tier == "standard":
        return 50
    if tier == "plus":
        return 75
    if tier == "pro":
        return 100
    if tier == "enterprise":
        return 150
    raise ValueError(f"unknown tier: {tier}")
