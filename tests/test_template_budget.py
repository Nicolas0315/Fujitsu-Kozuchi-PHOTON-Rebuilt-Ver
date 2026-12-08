import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from template_worker import render_bounded


class TemplateBudgetTest(unittest.TestCase):
    def test_normal_template_and_utf8_byte_boundary(self):
        template = "{{ messages[0].content }}"
        history = [{"role": "user", "content": "猫"}]
        self.assertEqual(render_bounded(template, {}, history, max_output=3), "猫")
        with self.assertRaisesRegex(ValueError, "output budget"):
            render_bounded(template, {}, history, max_output=2)

    def test_inkling_suffix_counts_against_output_budget(self):
        template = "<|end_message|>"
        extra = {"reasoning_effort": "none"}
        expected = template + "<|message_model|><|content_text|>"
        self.assertEqual(render_bounded(template, extra, [], max_output=len(expected)), expected)
        with self.assertRaisesRegex(ValueError, "output budget"):
            render_bounded(template, extra, [], max_output=len(expected)-1)

    def test_deadline_terminates_ordinary_template(self):
        with self.assertRaisesRegex(ValueError, "time budget"):
            render_bounded("hello", {}, [], timeout=0.000001)

    def test_memory_watchdog_terminates_ordinary_template(self):
        with self.assertRaisesRegex(ValueError, "memory budget"):
            render_bounded("hello", {}, [], max_memory=1)

    def test_template_diagnostics_are_preserved_and_bounded(self):
        with self.assertRaisesRegex(ValueError, "unsupported role"):
            render_bounded("{{ raise_exception('unsupported role') }}", {}, [])
        with self.assertRaisesRegex(ValueError, "TemplateSyntaxError"):
            render_bounded("{% if %}", {}, [])


if __name__ == "__main__":
    unittest.main()
