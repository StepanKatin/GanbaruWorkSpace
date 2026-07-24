from notifiers.base import Notifier

NOTIFIERS: dict[str, Notifier] = {}

def register_notifier(name: str):
    def deco(cls):
        instance = cls()
        NOTIFIERS[name] = instance
        return cls
    return deco

def get_enabled(names: list[str])-> list[Notifier]:
    return [NOTIFIERS[n] for n in names if n in NOTIFIERS]