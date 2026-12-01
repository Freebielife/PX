import copy
import unittest
from scripts.snapshot_codec import encode, decode, offline_seed


class OfflineSeedTests(unittest.TestCase):
    def test_partial_coverage_and_boundary(self):
        original = {"trades": {"since": 1, "asOf": 10, "rows": [
            {"time": 10, "tx": "a"}, {"time": 9, "tx": "b"},
            {"time": 9, "tx": "c"}, {"time": 1, "tx": "d"}]},
            "tradeHistory": {"complete": True}}
        before = copy.deepcopy(original)
        seed = offline_seed(original, 2)
        self.assertEqual(seed["trades"]["since"], 10)
        self.assertEqual([r["tx"] for r in seed["trades"]["rows"]], ["a"])
        self.assertFalse(seed["tradeHistory"]["complete"])
        self.assertEqual(decode(encode(seed)), seed)
        self.assertEqual(original, before)
