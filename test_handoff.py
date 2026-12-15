from pathlib import Path
import unittest
from handoff import decide, evaluate

class HandoffTest(unittest.TestCase):
    def test_fixture_contracts(self):
        result = evaluate(Path(__file__).with_name("cases.json"))
        for case in result["cases"]:
            with self.subTest(case=case["case"]):
                self.assertEqual(case["expected"], case["observed"])

    def test_empty_request_rejected(self):
        with self.assertRaises(ValueError):
            decide("   ", None)

    def test_long_request_preserved(self):
        message = "  Charged twice.\n" + "Details. " * 120
        self.assertEqual(message, decide(message, None)["original_message"])

    def test_nested_intents_handled_without_crash(self):
        result = decide("Hello", {"intents": [{"type": "booking"}], "uncertain": False})
        self.assertEqual(result["reason"], "invalid_proposal")

if __name__ == "__main__":
    unittest.main()
