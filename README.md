# Message Intelligence System

A local, rule-based pipeline that reads chronological chat messages, classifies each into one of six categories, extracts tasks and events, and detects and masks sensitive information. No message content is sent to any external AI service; everything runs on-device with Python's standard library plus Flask for the demo dashboard.

## Folder structure

```
message-intel-system/
  src/                  core pipeline modules
    data_loader.py       CSV loading, chronological sort
    text_utils.py         shared prefix-stripping helper
    classifier.py         Part 1: message classification
    extractor.py           Part 2: task / event extraction
    sensitivity.py          Part 3: sensitive info detection + masking
    pipeline.py              orchestrates the three parts, writes JSON
  app/                   Flask web dashboard (cloud demo)
    app.py
    templates/index.html
    static/style.css, app.js
  scripts/run_pipeline.py   command line entry point
  tests/test_pipeline.py    unit tests
  outputs/                  generated JSON files (created at run time)
  data/                     put messages.csv and mandatory_demo_ids.csv here locally; never committed
  requirements.txt
  Procfile                  for cloud deployment
```

## How to run locally

```
pip install -r requirements.txt
python scripts/run_pipeline.py --messages data/messages.csv --mandatory-ids data/mandatory_demo_ids.csv --output-dir outputs
python app/app.py
```

Then open `http://localhost:5000`. The dashboard runs the pipeline once at startup and serves the results; the message explorer at the bottom supports search and category filtering.

Run the tests with:

```
python -m unittest discover -s tests
```

## Part 1: How message classification works

The dataset in this assessment is machine-generated from a fixed set of sentence templates (e.g. `"Reminder: X happens on <date> at <time> in <location>."`, `"Use code SAVE##"`, `"Your OTP is ######"`). Rather than training a black-box model on such a small, templated set — which would just memorize the templates and offer no real transparency — the classifier uses ordered regular-expression rules that check for the linguistic signal each category actually depends on:

1. **Sensitive information** — checked first, since a sensitive value (password, OTP, token, card, bank account, ID number, address, phone number) should never be filed under a different category by accident.
2. **Meeting or event** — phrases like `Calendar update:`, `Reminder: ... happens on`, `is scheduled for`, `Please join the`, `Are you available for`.
3. **Action required** — phrases like `Can you`, `Please submit/reply/confirm/complete/review/call`, `Don't forget to`, `I need you to`, `is due on`, `Could you send`.
4. **Promotional** — discount codes (`Use code SAVE##`), `Flash sale`, `cashback`, `reward points`, `subscription`, etc.
5. **Personal information** — first-person preference/profile statements (`For my profile,`, `Personal note:`, `Remember that I ...`) that are not themselves credentials.
6. **General information** — the fallback: factual status updates with no request, date, or sensitive value.

Every message in the source CSV carries one of nine filler prefixes (`For today:`, `FYI:`, `Quick update:`, `Can you help?`, etc.) that are cosmetic and unrelated to the category. These are stripped by `text_utils.strip_prefixes` before any rule is applied — this matters because a filler prefix like `"Can you help?"` in front of a general-information sentence would otherwise falsely trigger the action-required rule.

**Confidence scoring** is rule-based, not a black box:
- 0.9–0.95 when a message fully matches a category's core template and, for action items, includes an explicit date.
- 0.85 for personal-information matches (slightly lower because the boundary with general information is softer).
- 0.65 when a message clearly requests an action but has no explicit deadline (timing unresolved).
- 0.5–0.55 for six deliberately vague messages in the dataset (e.g. `"Let us meet sometime next week."`, `"The review could be Friday afternoon."`, `"Could you send it soon?"`) where even a human reader cannot say with certainty whether this is a task, an event, or nothing actionable. These are the intentionally uncertain cases worth showing in the demonstration video.

Every classification includes a plain-language `reason` describing which signal triggered it.

## Part 2: How task and event extraction works

`extractor.py` runs five event templates and five task templates as regular expressions against the prefix-stripped message text, in that order (events first, since a message like `"Please join the AI workshop on ..."` should not be mistaken for a generic action item). Each pattern captures only what is explicitly present in the sentence:

- Event fields: `title`, `date`, `time`, `location`.
- Task fields: `title`, `deadline`.

**Nothing is inferred beyond what the regex captures.** If a message does not match any of the ten templates — for example `"Let us meet sometime next week."` or `"Maya asked whether the demo was ready."` — no item is extracted at all, rather than guessing a title or date. This directly satisfies the assignment's "do not guess missing information" rule: the system's silence on those messages is itself the correct behaviour, and `person` is left `null` throughout because no message in the dataset names a task owner or invitee explicitly.

`priority` is assigned by a small heuristic, explained so it is not a mystery:
- Tasks: `high` if the message uses `"Don't forget to"`, `medium` for `"Can you"` / `"Please"` / `"I need you to"` phrasing, `low` otherwise.
- Events: `high` for interview/client-discussion/seminar-type events, `low` for informal personal events (`family dinner`), `medium` otherwise.

## Part 3: How sensitive information is detected and masked

`sensitivity.py` matches ten sensitive-value patterns found in the dataset: one-time passwords, passwords, access tokens, account recovery codes, card numbers, bank account numbers, identification numbers, home addresses, phone numbers, and medical test results. Each rule captures only the value portion of the sentence (never the whole message) and returns:

- `sensitivity_type`
- `risk` (`high` for credentials/financial identifiers, `medium` for addresses, phone numbers, ID numbers, and medical details)
- `masked_text` — the original message with the captured value replaced by asterisks, keeping at most the first two characters visible so the value cannot be reconstructed
- `recommended_action` — `do_not_store` for credentials and financial/account identifiers, `ask_for_confirmation` for personal identifiers and contact details

Masking happens inside the pipeline itself, before any output file, log, or web page is generated — `app.py` only ever renders `masked_text` for a message once a sensitivity finding exists, so a raw sensitive value never reaches a template, a JSON file, or (by extension) a screenshot or recording.

## Assumptions and limitations

- The classifier and extractor are built around the specific sentence templates present in this dataset. They are not a general-purpose NLP system — a differently worded message (e.g. from a real inbox) would need new template rules or a proper trained model to be classified correctly. This is a deliberate, disclosed trade-off given a small, templated, offline dataset.
- Six messages are intentionally ambiguous in the source data and are classified with reduced confidence (0.5–0.65) rather than forced into a category with false certainty.
- Sensitive-value detection depends on the value appearing after a recognizable phrase (e.g. `"password ..."`, `"OTP is ..."`). A sensitive value with no such lead-in phrase would not be caught — this is a limitation of a phrase-anchored regex approach and is called out explicitly rather than hidden.
- `person` is always `null` in extracted items because the dataset never names a task owner or event invitee in a way that could be captured without guessing.
- With more time, a natural next step would be to add a lightweight local embedding-similarity fallback (e.g. sentence-transformers run offline) for messages that do not match any template, so unseen phrasings degrade gracefully instead of falling through to "general information" by default.

## AI-tool usage declaration

This codebase was developed with the assistance of an AI coding assistant (Claude, by Anthropic), used interactively to help design the rule set, write the Python modules, and build the Flask dashboard. The dataset's structure was inspected first (message templates, sender distribution, sensitive-value formats) and the classification/extraction/masking rules were derived directly from that inspection rather than guessed. No message content was sent to any external AI or third-party service as part of the pipeline itself — the AI assistant was used only as a local development tool during the build, and had access to the dataset only for local template analysis while building the code, never as an external processing step within the running system. All rules, confidence scores, and outputs in this document are testable and explainable, per the assignment's disclosure requirement.

## Deploying to a free cloud host

The dataset must not be committed to the public repository, so it is excluded via `.gitignore`. To run the live demo with the real data without publishing it:

1. Push this repository (without `data/messages.csv` or `data/mandatory_demo_ids.csv`) to GitHub.
2. Create a free Web Service on Render (or Railway):
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn --chdir app app:app --bind 0.0.0.0:$PORT`
3. Upload the two CSV files as **Secret Files** (Render: Settings → Secret Files; Railway: use a Volume or a base64 environment variable decoded on startup) rather than committing them.
4. Set environment variables `MESSAGES_PATH` and `MANDATORY_PATH` to point at the uploaded secret file locations (e.g. `/etc/secrets/messages.csv`).
5. Deploy. The service reads the CSVs at startup only, so the dataset never touches the public git history.
