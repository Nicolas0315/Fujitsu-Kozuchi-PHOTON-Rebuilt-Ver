import json
import unittest

from guarded_reading import evaluate


class GuardedReadingTests(unittest.TestCase):
    def test_guard_does_not_choose_by_correctness(self):
        # Accept the wrong valid code even with a correct baseline. Retry the
        # invalid output even if the baseline is itself malformed.
        pairs = [
            ("517", " 517\n", "999"),
            ("284", "517", "284"),
            ("007", "００７", " 007"),
            ("123", "1 23", "123"),
            ("936", "", "9."),
        ]
        rows = [json.dumps(dict(expected=e, hiergen=h, baseline=b)) for e, h, b in pairs]
        self.assertEqual(evaluate(rows), {
            "cases": 5, "fallbacks": 3, "fallback_rate": 3 / 5,
            "hiergen_correct": 1, "baseline_correct": 3, "routed_correct": 3,
            "accepted_but_wrong": 1,
        })

    def test_rejects_empty_and_invalid_input(self):
        valid = json.dumps(dict(expected="111", hiergen="111", baseline="111"))
        for malformed in ("", "{}", "[]", "invalid JSON",
                          '{"expected":"111","hiergen":null,"baseline":"111"}',
                          '{"expected":"１１１","hiergen":"111","baseline":"111"}'):
            with self.subTest(malformed=malformed), self.assertRaisesRegex(ValueError, "line 2"):
                evaluate([valid, malformed])
        with self.assertRaisesRegex(ValueError, "no cases"):
            evaluate([])


if __name__ == "__main__":
    unittest.main()
