from ledger.summary import Ledger


def summarize_batch(items) -> int:
    ledger = Ledger()
    for entry_id, amount_cents, tier in items:
        ledger.add(entry_id, amount_cents, tier)
    return ledger.total_cents()
