import json
import os

from src.classifier import classify
from src.data_loader import load_mandatory_ids, load_messages
from src.extractor import extract_item
from src.sensitivity import detect_sensitive


def run_pipeline(messages_path, mandatory_ids_path, output_dir):
    messages = load_messages(messages_path)
    mandatory_ids = load_mandatory_ids(mandatory_ids_path)

    classifications = []
    extracted_items = []
    sensitive_findings = []
    counters = {"task": 0, "event": 0}

    for message in messages:
        classification = classify(message.message_id, message.text)
        classifications.append(classification)

        item = extract_item(message.message_id, message.text, counters)
        if item:
            extracted_items.append(item)

        finding = detect_sensitive(message.message_id, message.text)
        if finding:
            sensitive_findings.append(finding)

    mandatory_results = []
    classification_by_id = {c["message_id"]: c for c in classifications}
    for message_id in mandatory_ids:
        mandatory_results.append(classification_by_id.get(message_id))

    os.makedirs(output_dir, exist_ok=True)

    with open(os.path.join(output_dir, "classifications.json"), "w", encoding="utf-8") as f:
        json.dump(classifications, f, indent=2)

    with open(os.path.join(output_dir, "extracted_items.json"), "w", encoding="utf-8") as f:
        json.dump(extracted_items, f, indent=2)

    with open(os.path.join(output_dir, "sensitive_findings.json"), "w", encoding="utf-8") as f:
        json.dump(sensitive_findings, f, indent=2)

    with open(os.path.join(output_dir, "mandatory_demo_results.json"), "w", encoding="utf-8") as f:
        json.dump(mandatory_results, f, indent=2)

    summary = {
        "total_messages": len(messages),
        "category_counts": _count_categories(classifications),
        "extracted_task_count": sum(1 for i in extracted_items if i["type"] == "task"),
        "extracted_event_count": sum(1 for i in extracted_items if i["type"] == "event"),
        "sensitive_finding_count": len(sensitive_findings),
        "mandatory_id_count": len(mandatory_ids),
    }

    with open(os.path.join(output_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return {
        "classifications": classifications,
        "extracted_items": extracted_items,
        "sensitive_findings": sensitive_findings,
        "mandatory_results": mandatory_results,
        "summary": summary,
    }


def _count_categories(classifications):
    counts = {}
    for item in classifications:
        counts[item["category"]] = counts.get(item["category"], 0) + 1
    return counts
