import re

from src.text_utils import strip_prefixes

EVENT_PATTERNS = [
    re.compile(
        r"Calendar update: (?P<title>[^,]+), (?P<date>\d{4}-\d{2}-\d{2}) at "
        r"(?P<time>\d{1,2}:\d{2}), (?P<location>[^.]+)\."
    ),
    re.compile(
        r"Reminder: (?P<title>[^.]+?) happens on (?P<date>\d{4}-\d{2}-\d{2}) at "
        r"(?P<time>\d{1,2}:\d{2}) in (?P<location>[^.]+)\."
    ),
    re.compile(
        r"The (?P<title>[^.]+?) is scheduled for (?P<date>\d{4}-\d{2}-\d{2}) at "
        r"(?P<time>\d{1,2}:\d{2}) in (?P<location>[^.]+)\."
    ),
    re.compile(
        r"Please join the (?P<title>[^.]+?) on (?P<date>\d{4}-\d{2}-\d{2}), "
        r"(?P<time>\d{1,2}:\d{2}) at (?P<location>[^.]+)\."
    ),
    re.compile(
        r"Are you available for the (?P<title>[^?]+?) at (?P<time>\d{1,2}:\d{2}) on "
        r"(?P<date>\d{4}-\d{2}-\d{2})\? Location: (?P<location>[^.]+)\."
    ),
]

TASK_PATTERNS = [
    re.compile(r"Can you (?P<task>.+?) before (?P<date>\d{4}-\d{2}-\d{2})\?"),
    re.compile(r"Please (?P<task>.+?) by (?P<date>\d{4}-\d{2}-\d{2})\."),
    re.compile(r"Don't forget to (?P<task>.+?); deadline is (?P<date>\d{4}-\d{2}-\d{2})\."),
    re.compile(r"I need you to (?P<task>.+?) by (?P<date>\d{4}-\d{2}-\d{2})\."),
    re.compile(r"(?P<task>.+?) is due on (?P<date>\d{4}-\d{2}-\d{2})\."),
]

HIGH_PRIORITY_EVENT_KEYWORDS = ["interview", "client discussion", "seminar"]
LOW_PRIORITY_EVENT_KEYWORDS = ["family dinner"]


def event_priority(title):
    lowered = title.lower()
    for keyword in HIGH_PRIORITY_EVENT_KEYWORDS:
        if keyword in lowered:
            return "high"
    for keyword in LOW_PRIORITY_EVENT_KEYWORDS:
        if keyword in lowered:
            return "low"
    return "medium"


def task_priority(text):
    lowered = text.lower()
    if "don't forget" in lowered:
        return "high"
    if "i need you to" in lowered:
        return "medium"
    if "can you" in lowered or "please" in lowered:
        return "medium"
    return "low"


def extract_item(message_id, raw_text, counters):
    text = strip_prefixes(raw_text)

    for pattern in EVENT_PATTERNS:
        match = pattern.search(text)
        if match:
            data = match.groupdict()
            counters["event"] += 1
            return {
                "item_id": "EVENT_{:03d}".format(counters["event"]),
                "type": "event",
                "title": data["title"].strip(),
                "description": raw_text,
                "date": data.get("date"),
                "time": data.get("time"),
                "location": data.get("location", "").strip() or None,
                "person": None,
                "priority": event_priority(data["title"]),
                "source_message_id": message_id,
            }

    for pattern in TASK_PATTERNS:
        match = pattern.search(text)
        if match:
            data = match.groupdict()
            counters["task"] += 1
            return {
                "item_id": "TASK_{:03d}".format(counters["task"]),
                "type": "task",
                "title": data["task"].strip(),
                "description": raw_text,
                "deadline": data.get("date"),
                "time": None,
                "person": None,
                "priority": task_priority(raw_text),
                "source_message_id": message_id,
            }

    return None
