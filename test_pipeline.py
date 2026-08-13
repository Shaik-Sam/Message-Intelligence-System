import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.classifier import classify
from src.extractor import extract_item
from src.sensitivity import detect_sensitive


class ClassifierTests(unittest.TestCase):
    def test_meeting_detected(self):
        result = classify("MSG_TEST", "Calendar update: family dinner, 2026-09-19 at 10:00, the library.")
        self.assertEqual(result["category"], "meeting_or_event")

    def test_action_with_deadline(self):
        result = classify("MSG_TEST", "Please submit the weekly report by 2026-09-07.")
        self.assertEqual(result["category"], "action_required")
        self.assertGreater(result["confidence"], 0.8)

    def test_action_without_deadline_has_lower_confidence(self):
        result = classify("MSG_TEST", "For today: Please call Maya when you are free.")
        self.assertEqual(result["category"], "action_required")
        self.assertLess(result["confidence"], 0.8)

    def test_promotional(self):
        result = classify("MSG_TEST", "Flash sale on laptops starts at 6 PM. Use code SAVE23.")
        self.assertEqual(result["category"], "promotional")

    def test_sensitive_password(self):
        result = classify("MSG_TEST", "Use password BlueRiver#29 to sign in to the test account.")
        self.assertEqual(result["category"], "sensitive_information")

    def test_personal_information(self):
        result = classify("MSG_TEST", "For my profile, my favourite language is Python.")
        self.assertEqual(result["category"], "personal_information")

    def test_filler_prefix_not_misread_as_action(self):
        result = classify("MSG_TEST", "Can you help? The shuttle leaves every thirty minutes.")
        self.assertEqual(result["category"], "general_information")


class ExtractorTests(unittest.TestCase):
    def test_task_extraction(self):
        counters = {"task": 0, "event": 0}
        item = extract_item("MSG_TEST", "Please submit the weekly report by 2026-09-07.", counters)
        self.assertEqual(item["type"], "task")
        self.assertEqual(item["deadline"], "2026-09-07")

    def test_event_extraction(self):
        counters = {"task": 0, "event": 0}
        item = extract_item(
            "MSG_TEST",
            "Reminder: mentor catch-up happens on 2026-09-16 at 11:00 in the city clinic.",
            counters,
        )
        self.assertEqual(item["type"], "event")
        self.assertEqual(item["date"], "2026-09-16")
        self.assertEqual(item["time"], "11:00")

    def test_no_extraction_for_vague_message(self):
        counters = {"task": 0, "event": 0}
        item = extract_item("MSG_TEST", "Let us meet sometime next week.", counters)
        self.assertIsNone(item)


class SensitivityTests(unittest.TestCase):
    def test_otp_masked(self):
        finding = detect_sensitive("MSG_TEST", "Your OTP is 482193. It expires in 10 minutes.")
        self.assertEqual(finding["sensitivity_type"], "one_time_password")
        self.assertNotIn("482193", finding["masked_text"])

    def test_no_false_positive(self):
        finding = detect_sensitive("MSG_TEST", "The office Wi-Fi will be under maintenance tonight.")
        self.assertIsNone(finding)


if __name__ == "__main__":
    unittest.main()
