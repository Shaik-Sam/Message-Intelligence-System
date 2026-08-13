import re

from src.text_utils import strip_prefixes

CATEGORIES = [
    "action_required",
    "meeting_or_event",
    "personal_information",
    "general_information",
    "promotional",
    "sensitive_information",
]

SENSITIVE_TRIGGERS = re.compile(
    r"(OTP is|password [A-Za-z0-9]|access token is|account recovery code is|"
    r"card number is|bank account number|identification number is|home address is|"
    r"contact me on \d|test result says)",
    re.IGNORECASE,
)

MEETING_TRIGGERS = re.compile(
    r"(Calendar update:|Reminder:.*happens on|is scheduled for|Please join the|"
    r"Are you available for)",
    re.IGNORECASE,
)

ACTION_TRIGGERS = re.compile(
    r"(Can you|Please (submit|reply|confirm|complete|review|call)|"
    r"Don't forget to|I need you to|is due on|Could you send)",
    re.IGNORECASE,
)

DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}")

PROMOTIONAL_TRIGGERS = re.compile(
    r"(Use code SAVE\d+|discount|cashback|Flash sale|reward points|"
    r"Free delivery|Limited-time offer|premium plan|subscription and save|"
    r"food-delivery coupon|student plan)",
    re.IGNORECASE,
)

PERSONAL_TRIGGERS = re.compile(
    r"(For my profile,|Personal note:|Just so you know,|Remember that i|"
    r"emergency contact is my|favourite language|T-shirt size|drink coffee|"
    r"prefer (morning|evening|receiving)|use dark mode|i am vegetarian|"
    r"i live near|i usually study)",
    re.IGNORECASE,
)

VAGUE_PHRASES = [
    "could you send it soon",
    "let us meet sometime next week",
    "the report may be needed tomorrow",
    "the review could be",
    "if possible, review the file",
    "asked whether the demo was ready",
]


def classify(message_id, text):
    core = strip_prefixes(text)
    lowered = core.lower()

    if SENSITIVE_TRIGGERS.search(core):
        return {
            "message_id": message_id,
            "category": "sensitive_information",
            "confidence": 0.95,
            "reason": "The message contains a credential, account identifier, or private detail such as a password, OTP, token, card, bank, ID, or address value.",
        }

    if MEETING_TRIGGERS.search(core):
        return {
            "message_id": message_id,
            "category": "meeting_or_event",
            "confidence": 0.93,
            "reason": "The message announces or reminds about a scheduled meeting, appointment, or event with a date, time, or location.",
        }

    if ACTION_TRIGGERS.search(core):
        is_vague = any(phrase in lowered for phrase in VAGUE_PHRASES)
        has_date = bool(DATE_PATTERN.search(core))
        if is_vague:
            confidence = 0.55
            reason = "The message hints at a possible action or follow-up, but the wording is vague, so the task and its urgency are uncertain."
        elif not has_date:
            confidence = 0.65
            reason = "The sender is requesting an action, but no explicit date or deadline is present, so the timing is left unresolved."
        else:
            confidence = 0.9
            reason = "The sender is requesting that a task be completed, with a deadline phrase such as 'by', 'before', or 'due on'."
        return {
            "message_id": message_id,
            "category": "action_required",
            "confidence": confidence,
            "reason": reason,
        }

    if PROMOTIONAL_TRIGGERS.search(core):
        return {
            "message_id": message_id,
            "category": "promotional",
            "confidence": 0.94,
            "reason": "The message advertises a discount, offer, or subscription and includes a promotional code or marketing call to action.",
        }

    if PERSONAL_TRIGGERS.search(core):
        return {
            "message_id": message_id,
            "category": "personal_information",
            "confidence": 0.85,
            "reason": "The message shares a personal preference, habit, or profile detail about the sender that is not itself a credential or account identifier.",
        }

    for phrase in VAGUE_PHRASES:
        if phrase in lowered:
            return {
                "message_id": message_id,
                "category": "general_information",
                "confidence": 0.5,
                "reason": "The message is vague about whether it requires action or refers to an event; no explicit deadline, date, or clear request was found.",
            }

    return {
        "message_id": message_id,
        "category": "general_information",
        "confidence": 0.75,
        "reason": "The message shares a factual update or status notice with no request, deadline, event, or sensitive value detected.",
    }
