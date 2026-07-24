from dataclasses import dataclass

@dataclass
class DueEvent:
    msg_id: str
    event_id: str
    unic_id: str
    title: str
    due_at: str
    source: str
    nc_uid: str
    kind: str

def parse_message(msg_id: str, fields: dict) -> DueEvent:
    return DueEvent(
        msg_id=msg_id,
        event_id=fields["event_id"],
        unic_id=fields["unic_id"],
        title=fields.get("title", ""),
        due_at=fields.get("due_at", ""),
        source=fields.get("source", ""),
        nc_uid=fields.get("nc_uid", ""),
        kind=fields.get("kind", ""),
        )