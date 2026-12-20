"""Model-free checks for the December pilot, without simulated research results."""
import unittest

from scripts.first_export import check_rows, first_word
from scripts.first_series import BASE, inputs, matrix, read_json


class FirstSeriesTests(unittest.TestCase):
    def test_pilot(self):
        jobs = list(matrix())
        names = [name for name, _, _ in jobs]
        self.assertEqual(len(names), 58)
        self.assertEqual(len(set(names)), len(names))
        for profile in ("quality_", "performance_"):
            self.assertEqual(sum(name.startswith(profile) for name in names), 12)
        expected = {c["name"]: c for c in read_json(BASE / "stability/manifest.json")["conditions"]}
        total = 0
        for name, variant, layers in jobs:
            _, cfg, steering, dataset, prompts = inputs(name, variant)
            self.assertEqual(cfg["layers"], [8, 32, 56])
            self.assertEqual(cfg["alphas"], [-1., 1., 2.])
            self.assertFalse(steering["cache"])
            self.assertEqual(len(prompts.prompts), 70 if name == "identity" else 10)
            if name.startswith("stability_"):
                self.assertEqual(dataset.hash, expected.pop(name)["dataset_hash"])
            if not name.startswith("performance_"):
                self.assertEqual(layers, 65)
            total += len(prompts.prompts) * 10
        self.assertFalse(expected)
        self.assertEqual(total, 6400)

    def test_literal_only(self):
        self.assertEqual(first_word(" **NEIN**, natürlich"), "nein")
        self.assertEqual(first_word("„Ja!“"), "ja")
        for text in ("", "Eine Antwort", "Januar", "Das stimmt, ja.", "Neinigkeit"):
            self.assertEqual(first_word(text), "sonstig")

    def test_missing_duplicate_and_bad_limit(self):
        meta = dict(run_id="test", layers=[8], alphas=[1])
        prompts = {"p": {"prompt": "?"}}
        base = dict(prompt_id="p", prompt="?", layer=None, alpha=0, seed=42, repeat_id=0,
                    assistant_prefix_has_think=False, output_tokens=1, prompt_tokens=1,
                    finish_reason="eog", total_time=1, generation_time=0)
        changed = dict(base, layer=8, alpha=1)
        check_rows([base, changed], prompts, meta)
        for rows in ([base], [base, base], [base, dict(changed, output_tokens=512)]):
            with self.assertRaises(ValueError):
                check_rows(rows, prompts, meta)
