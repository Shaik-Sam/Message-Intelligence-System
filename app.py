import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from flask import Flask, jsonify, render_template, request

from src.data_loader import load_mandatory_ids, load_messages
from src.pipeline import run_pipeline

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MESSAGES_PATH = os.environ.get("MESSAGES_PATH", os.path.join(BASE_DIR, "data", "messages.csv"))
MANDATORY_PATH = os.environ.get("MANDATORY_PATH", os.path.join(BASE_DIR, "data", "mandatory_demo_ids.csv"))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

app = Flask(__name__)

STATE = {}


def get_state():
    if not STATE:
        result = run_pipeline(MESSAGES_PATH, MANDATORY_PATH, OUTPUT_DIR)
        messages = load_messages(MESSAGES_PATH)
        mandatory_ids = load_mandatory_ids(MANDATORY_PATH)
        message_lookup = {m.message_id: m for m in messages}
        STATE["result"] = result
        STATE["message_lookup"] = message_lookup
        STATE["mandatory_ids"] = mandatory_ids
    return STATE


@app.route("/")
def dashboard():
    state = get_state()
    result = state["result"]
    message_lookup = state["message_lookup"]

    classification_lookup = {c["message_id"]: c for c in result["classifications"]}
    sensitive_lookup = {s["message_id"]: s for s in result["sensitive_findings"]}

    mandatory_rows = []
    for message_id in state["mandatory_ids"]:
        classification = classification_lookup.get(message_id)
        sensitive = sensitive_lookup.get(message_id)
        message = message_lookup.get(message_id)
        mandatory_rows.append(
            {
                "message_id": message_id,
                "text": sensitive["masked_text"] if sensitive else (message.text if message else ""),
                "category": classification["category"] if classification else "unknown",
                "confidence": classification["confidence"] if classification else 0,
                "reason": classification["reason"] if classification else "",
            }
        )

    tasks = [i for i in result["extracted_items"] if i["type"] == "task"][:8]
    events = [i for i in result["extracted_items"] if i["type"] == "event"][:8]
    sensitive_sample = result["sensitive_findings"][:12]

    return render_template(
        "index.html",
        summary=result["summary"],
        mandatory_rows=mandatory_rows,
        tasks=tasks,
        events=events,
        sensitive_sample=sensitive_sample,
    )


@app.route("/api/messages")
def api_messages():
    state = get_state()
    result = state["result"]
    message_lookup = state["message_lookup"]
    sensitive_lookup = {s["message_id"]: s for s in result["sensitive_findings"]}

    category_filter = request.args.get("category")
    search = request.args.get("q", "").lower()

    rows = []
    for classification in result["classifications"]:
        if category_filter and classification["category"] != category_filter:
            continue
        message = message_lookup.get(classification["message_id"])
        sensitive = sensitive_lookup.get(classification["message_id"])
        text = sensitive["masked_text"] if sensitive else (message.text if message else "")
        if search and search not in text.lower():
            continue
        rows.append(
            {
                "message_id": classification["message_id"],
                "timestamp": message.timestamp if message else "",
                "sender": message.sender if message else "",
                "text": text,
                "category": classification["category"],
                "confidence": classification["confidence"],
                "reason": classification["reason"],
            }
        )

    return jsonify(rows[:200])


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
