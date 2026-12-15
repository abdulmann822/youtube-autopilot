import importlib.util
from pathlib import Path
import unittest

MODULE = Path(__file__).resolve().parents[1] / "scripts" / "validate_queue.py"
spec = importlib.util.spec_from_file_location("validate_queue", MODULE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class QueueValidationTests(unittest.TestCase):
    def test_empty_queue_is_valid(self):
        self.assertEqual(module.validate({"version": 1, "items": []}), [])

    def test_valid_short_item(self):
        item = {"id": "s1", "topic": "Example", "format": "short", "language": "English + Urdu", "status": "draft"}
        self.assertEqual(len(module.validate({"version": 1, "items": [item]})), 1)

    def test_rejects_duplicate_ids(self):
        item = {"id": "x", "topic": "Example", "format": "short", "language": "English", "status": "draft"}
        with self.assertRaises(ValueError):
            module.validate({"version": 1, "items": [item, item]})

    def test_rejects_unknown_format(self):
        item = {"id": "x", "topic": "Example", "format": "reel", "language": "English", "status": "draft"}
        with self.assertRaises(ValueError):
            module.validate({"version": 1, "items": [item]})


if __name__ == "__main__":
    unittest.main()
