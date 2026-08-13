import csv
from dataclasses import dataclass


@dataclass
class Message:
    message_id: str
    timestamp: str
    sender: str
    text: str


def load_messages(path):
    messages = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            messages.append(
                Message(
                    message_id=row["message_id"].strip(),
                    timestamp=row["timestamp"].strip(),
                    sender=row["sender"].strip(),
                    text=row["message"].strip(),
                )
            )
    messages.sort(key=lambda m: m.timestamp)
    return messages


def load_mandatory_ids(path):
    ids = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ids.append(row["message_id"].strip())
    return ids
