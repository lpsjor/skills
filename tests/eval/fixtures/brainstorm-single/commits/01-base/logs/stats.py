from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class Record:
    day: str
    size: int


def load_records(rows: List[Tuple[str, int]]) -> List[Record]:
    return [Record(day=day, size=size) for day, size in rows]
