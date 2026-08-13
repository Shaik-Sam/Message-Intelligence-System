PREFIXES = [
    "For today: ",
    "FYI: ",
    "Just checking\u2014",
    "Please note: ",
    "Quick update: ",
    "Important: ",
    "One more thing: ",
    "Can you help? ",
    "Hi, ",
]


def strip_prefixes(text):
    changed = True
    while changed:
        changed = False
        for prefix in PREFIXES:
            if text.startswith(prefix):
                text = text[len(prefix):]
                changed = True
    return text
