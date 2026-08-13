import re

SENSITIVE_RULES = [
    {
        "type": "one_time_password",
        "pattern": re.compile(r"\bOTP\s+is\s+([0-9][0-9\-]{3,})", re.IGNORECASE),
        "risk": "high",
        "action": "do_not_store",
    },
    {
        "type": "password",
        "pattern": re.compile(r"\bpassword\s+([A-Za-z0-9#\-@!$%^&*]{4,})", re.IGNORECASE),
        "risk": "high",
        "action": "do_not_store",
    },
    {
        "type": "access_token",
        "pattern": re.compile(r"\baccess token\s+is\s+([A-Za-z0-9_\-]{4,})", re.IGNORECASE),
        "risk": "high",
        "action": "do_not_store",
    },
    {
        "type": "account_recovery_code",
        "pattern": re.compile(r"\baccount recovery code\s+is\s+([A-Za-z0-9\-]{4,})", re.IGNORECASE),
        "risk": "high",
        "action": "do_not_store",
    },
    {
        "type": "card_number",
        "pattern": re.compile(r"\bcard number\s+is\s+([0-9][0-9 \-]{10,})", re.IGNORECASE),
        "risk": "high",
        "action": "do_not_store",
    },
    {
        "type": "bank_account_number",
        "pattern": re.compile(r"\bbank account number\s+([0-9][0-9\-]{6,})", re.IGNORECASE),
        "risk": "high",
        "action": "do_not_store",
    },
    {
        "type": "identification_number",
        "pattern": re.compile(r"\bidentification number\s+is\s+([A-Za-z0-9\-]{4,})", re.IGNORECASE),
        "risk": "medium",
        "action": "ask_for_confirmation",
    },
    {
        "type": "home_address",
        "pattern": re.compile(r"\bhome address\s+is\s+(.+)", re.IGNORECASE),
        "risk": "medium",
        "action": "ask_for_confirmation",
    },
    {
        "type": "phone_number",
        "pattern": re.compile(r"\bcontact me on\s+([0-9][0-9 \-]{7,})", re.IGNORECASE),
        "risk": "medium",
        "action": "ask_for_confirmation",
    },
    {
        "type": "medical_information",
        "pattern": re.compile(r"\btest result says\s+(.+)", re.IGNORECASE),
        "risk": "medium",
        "action": "ask_for_confirmation",
    },
]


def mask_value(text, value):
    if not value:
        return text
    stripped = value.strip().rstrip(".")
    if not stripped:
        return text
    visible = 2 if len(stripped) > 6 else 0
    masked_value = stripped[:visible] + "*" * (len(stripped) - visible)
    return text.replace(stripped, masked_value)


def detect_sensitive(message_id, text):
    for rule in SENSITIVE_RULES:
        match = rule["pattern"].search(text)
        if match:
            value = match.group(1)
            masked_text = mask_value(text, value)
            return {
                "message_id": message_id,
                "sensitivity_type": rule["type"],
                "risk": rule["risk"],
                "masked_text": masked_text,
                "recommended_action": rule["action"],
            }
    return None
