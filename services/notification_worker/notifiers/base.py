from typing import Protocol
from stream.contract import DueEvent

class Notifier(Protocol):
    name: str

    async def send(self, event: DueEvent, user: dict) -> None:
        pass

