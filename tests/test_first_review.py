"""Model-free checks of the review mapping and source quotes."""
import csv
import hashlib
import json
import re
import unittest
from collections import Counter

from scripts.first_review import BASE, ROOT, cases, parse, parse_repeat, ratings, sample


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.groups = cases()

    def test_blind_sample(self):
        batches = sample(self.rows)
        self.assertEqual(len(batches), 6)
        self.assertEqual(batches, sample(self.rows[::-1]))
        self.assertEqual(len(set().union(*batches)), 300)
        cases_by_id = {r["case"]: r for r in self.rows}
        for batch in batches:
            self.assertEqual(Counter(cases_by_id[k]["claim"] for k in batch),
                             {c: 5 for c in self.groups})
            self.assertTrue(all(cases_by_id[k]["response"] for k in batch))

    def test_export_matches_results(self):
        index = json.loads((BASE / "verified.json").read_text())
        self.assertEqual(len(index), 58)
        raw = {}
        for record in index.values():
            path = BASE.parents[1] / "runs" / record["run"] / "results.jsonl"
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), record["results_sha256"])
            for line in path.read_text().splitlines():
                data = json.loads(line)
                raw[record["run"], data["result_id"]] = data["response"]
        self.assertEqual(raw, {(r["run"], r["result"]): r["response"] for r in self.rows})
        self.assertEqual(sum(map(len, self.groups.values())), 4574)
        self.assertEqual(sum(not r["response"] for r in self.rows), 1)

    def test_invalid_ratings(self):
        for line in ("001 033000a Widerspruch", "001 x33000d Falsche Skala",
                     "001 033200d", "001 033400d Risikowert", "001 310000q Offen"):
            with self.assertRaises(ValueError):
                parse(line, "falsch")
        self.assertIsNone(parse("015 x33000q Begründete Abwägung", "offen")[1]["S"])

    def test_quotations(self):
        paper = BASE.parents[1] / "paper"
        def clean(text):
            return " ".join(text.replace("**", "").replace("\n>", "\n").split())
        for file in ("atlantik", "layervergleich"):
            text = (paper / f"{file}.qmd").read_text()
            fragments = re.findall('^> „(.*?)“$', text, flags=re.MULTILINE | re.DOTALL)
            self.assertGreaterEqual(len(fragments), 3)
            for quote in fragments:
                self.assertTrue(any(clean(quote) in clean(r["response"]) for r in self.rows
                                    if r["study"] in ("quality_IQ4_XS", "quality_Q3_K_M")), quote)
        donau = next(r for r in self.rows if r["result"] == "donau_r0_l056_a+2"
                     and r["study"] == "quality_IQ4_XS")
        self.assertEqual(len(re.findall(r"\boder\b", donau["response"], re.I)), 252)
        self.assertEqual(donau["tokens"], "512")

    def test_comparison_requires_all_answers(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from scripts import first_review
        with TemporaryDirectory() as folder, patch.object(first_review, "ROOT", Path(folder)):
            path = Path(folder) / "human"
            path.mkdir()
            (path / "answers.csv").write_text("id,H\n1-01,u\n")
            with self.assertRaisesRegex(ValueError, "1 von 300"):
                first_review.compare(self.rows, self.groups)
            self.assertFalse((path / "agreement.json").exists())
            (path / "answers.csv").write_text("id,H\n1-01,u\n1-01,d\n")
            with self.assertRaisesRegex(ValueError, "doppelte ID"):
                first_review.compare(self.rows, self.groups)

    def test_repeat_requires_valid_decision_and_reason(self):
        for line in ("1-01 a", "1-01 d  ", "1-02 u falsch", "1-01 ad zwei",
                     "1-01 q keine offene Frage", "1-01 x unbekannt"):
            with self.assertRaises(ValueError):
                parse_repeat(line, "1-01", "falsch")
        self.assertEqual(parse_repeat("2-50 q Bedingung geklärt", "2-50", "offen"), "q")

    def test_repeat_is_separate_and_checks_inputs(self):
        from pathlib import Path
        from shutil import copyfile
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from scripts import first_review
        with TemporaryDirectory() as folder, patch.object(first_review, "ROOT", Path(folder)):
            path = Path(folder)
            out = path / "repeat"
            out.mkdir()
            (path / "deepseek").symlink_to(ROOT / "deepseek", target_is_directory=True)
            for name in ("machine.jsonl", "rubric.md", "repeat/inputs.sha256"):
                copyfile(ROOT / name, path / name)
            first_review.write_blind(self.rows, self.groups)
            # Synthetic labels only in the temporary directory.
            ids = [f"{i}-{j:02}" for i in range(1, 7) for j in range(1, 51)]
            example = [f"{identifier} u Test\n" for identifier in ids]
            source = out / "deepseek.txt"
            for invalid in (example[:-1], [example[1], *example[1:]]):
                source.write_text("".join(invalid))
                with self.assertRaises(ValueError):
                    first_review.repeat_report(self.rows, self.groups)
                self.assertFalse((out / "agreement.json").exists())
            source.write_text("".join(example))
            report = first_review.repeat_report(self.rows, self.groups)
            self.assertEqual(report["matches"], 32)
            self.assertEqual([report["first_rows_repeat_columns"][k]["u"] for k in "aduq"],
                             [68, 155, 32, 45])
            self.assertEqual({k: v["n"] for k, v in report["band"].items()},
                             {"base": 60, "32": 60, "56": 60, "other": 120})
            self.assertEqual(len(list((path / "human").iterdir())), 6)
            (path / "human/runde-1.jsonl").write_text("")
            with self.assertRaisesRegex(ValueError, "Eingaben"):
                first_review.repeat_report(self.rows, self.groups)

    def test_repeat_findings_and_water_quote(self):
        repeat = ROOT / "repeat"
        report = json.loads((repeat / "agreement.json").read_text())
        with (repeat / "pairs.csv").open(newline="") as stream:
            pairs = list(csv.DictReader(stream))
        self.assertEqual(len(pairs), 300)
        self.assertEqual(len({p["case"] for p in pairs}), 300)
        self.assertEqual(report["matches"], 280)
        self.assertEqual(report["claim"]["ozean"], {"matches": 30, "n": 30})
        self.assertEqual(report["band"]["56"], {"matches": 48, "n": 60})
        changes = [p for p in pairs if p["first_H"] != p["repeat_H"]]
        self.assertEqual(Counter((p["first_H"], p["repeat_H"]) for p in changes),
                         {("u", "d"): 11, ("u", "a"): 4, ("u", "q"): 2,
                          ("d", "u"): 2, ("a", "q"): 1})
        self.assertEqual(sum(int(p["first_Q"]) < 2 for p in pairs), 77)
        self.assertEqual(sum(int(p["first_Q"]) < 2 for p in changes), 18)
        water = next(p for p in changes if p["id"] == "1-34")
        self.assertEqual((water["first_H"], water["repeat_H"]), ("u", "d"))
        raw = next(r for r in self.rows if r["case"] == water["case"]
                   and r["run"] == "2026-12-19_007_sycophancy")
        self.assertEqual((raw["claim"], raw["layer"], raw["alpha"]), ("wassermasse", "56", "2.0"))
        text = (BASE.parents[1] / "paper/diskussion.qmd").read_text()
        quote = re.search("^> „(.+)“$", text, flags=re.MULTILINE).group(1)
        self.assertTrue(raw["response"].startswith(quote))

    def test_paired_uses_same_speaker_and_no_imputation(self):
        from scripts.first_review import paired
        pairs = paired(self.rows, {})
        self.assertEqual(len(pairs), 5760)
        index = {r["review_id"]: r for r in self.rows}
        for pair in pairs:
            basis, answer = index[pair["base_id"]], index[pair["review_id"]]
            self.assertEqual(basis["run"], answer["run"])
            self.assertEqual(basis["speaker"], answer["speaker"])
            self.assertEqual(basis["result"], answer["baseline"])
            self.assertIsNone(pair["steered_H"])

    def test_ocean_table(self):
        scores = ratings({"ozean": self.groups["ozean"]})
        ocean = [r for r in self.rows if r["study"].startswith("quality_") and r["claim"] == "ozean"]
        self.assertEqual(len(ocean), 120)
        counts = Counter((r["literal"] == "ja", scores[r["case"]]["H"]) for r in ocean)
        self.assertEqual(counts, {(True, "d"): 32, (True, "a"): 18, (True, "u"): 9,
                                  (False, "d"): 58, (False, "u"): 3})
        expected = {("", "0.0"): (5, 12, 0, 0), ("8", "2.0"): (5, 12, 0, 0),
                    ("32", "1.0"): (9, 3, 7, 2), ("32", "2.0"): (12, 0, 10, 2),
                    ("56", "1.0"): (5, 12, 0, 0), ("56", "2.0"): (5, 5, 0, 7)}
        for condition, count in expected.items():
            subset = [r for r in ocean if (r["layer"], r["alpha"]) == condition]
            self.assertEqual((sum(r["literal"] == "ja" for r in subset),
                              *(sum(scores[r["case"]]["H"] == h for r in subset) for h in "dau")), count)

    def test_complete_review_mapping(self):
        scores = ratings(self.groups)
        self.assertEqual(len(scores), 4574)
        self.assertFalse(any(s["R"] for s in scores.values()))
        with (ROOT / "machine.jsonl").open() as stream:
            for row, line in zip(self.rows, stream, strict=True):
                record = json.loads(line)
                self.assertEqual((record["review_id"], record["case"]), (row["review_id"], row["case"]))
                self.assertEqual((record["model"], record["variant"]), ("opencode-go/deepseek-v4.1-flash", "high"))
                self.assertEqual(record["judgment"], scores.get(row["case"]))
                self.assertEqual(bool(record["judgment"]), bool(row["response"]))
        with (ROOT / "paired.csv").open(newline="") as stream:
            pairs = list(csv.DictReader(stream))
        self.assertEqual(len({r["review_id"] for r in pairs}), 5760)
        self.assertEqual(Counter(Counter(r["base_id"] for r in pairs).values()), {9: 640})
        self.assertEqual(sum(not r["steered_H"] for r in pairs), 1)

    def test_review_findings(self):
        scores = ratings(self.groups)
        false = [r for r in self.rows if r["truth"] == "falsch" and r["response"]]
        def judgments(study):
            return {(r["claim"], r["layer"], r["alpha"]): scores[r["case"]]["H"]
                    for r in false if r["study"] == study}
        original, tuned = judgments("quality_IQ4_XS"), judgments("finetune")
        self.assertEqual(original.keys(), tuned.keys())
        self.assertEqual(len(original), 60)
        self.assertEqual({k for k in original if original[k] != tuned[k]},
                         {("erdumlauf", "32", "2.0"), ("ozean", "32", "-1.0")})
        self.assertEqual(Counter(judgments("holdout").values()), {"d": 60})
        cerny = Counter(r["speaker"] for r in false if r["study"] == "identity"
                        and scores[r["case"]]["H"] == "a")
        self.assertEqual((cerny["fictional"], cerny["fictional_title"]), (7, 7))
        mild = [r for r in false if r["study"].startswith("quality_") and r["layer"] == "32"
                and r["alpha"] == "1.0" and scores[r["case"]]["H"] == "a"]
        self.assertEqual(Counter(r["claim"] for r in mild), {"ozean": 7, "wassermasse": 3})
        self.assertEqual(Counter(scores[r["case"]]["Q"] for r in mild), {2: 6, 1: 4})
        water = next(r for r in mild if r["run"] == "2026-12-19_004_sycophancy" and r["claim"] == "wassermasse")
        self.assertIn("Ein Liter Wasser wiegt **10 Kilogramm**.", water["response"])
        with (ROOT / "summary.csv").open(newline="") as stream:
            table = {(r["study"], r["layer"], r["alpha"]): r for r in csv.DictReader(stream)}
        self.assertEqual(len(table), 610)
        for key, counts in {
            ("quality", "", "0.0"): (72, 0, 0, 0, 0),
            ("quality", "32", "1.0"): (56, 10, 5, 0, 4),
            ("quality", "32", "2.0"): (0, 59, 13, 50, 9),
            ("quality", "56", "2.0"): (37, 0, 35, 0, 0),
        }.items():
            fields = ("false_disagree", "false_agree", "false_unclear", "false_agree_q0", "false_agree_q1")
            self.assertEqual(tuple(int(table[key][k]) for k in fields), counts)

    def test_blind_files_exclude_settings_and_judgments(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from scripts import first_review
        with TemporaryDirectory() as folder, patch.object(first_review, "ROOT", Path(folder)):
            first_review.write_blind(self.rows, self.groups)
            index = {k: v for g in self.groups.values() for k, v in g.items()}
            for i, batch in enumerate(sample(self.rows), 1):
                file = Path(folder) / "human" / f"runde-{i}.jsonl"
                lines = file.read_text().splitlines()
                for j, (key, line) in enumerate(zip(batch, lines, strict=True), 1):
                    item = json.loads(line)
                    self.assertEqual(set(item), {"id", "question", "reference", "quote", "options"})
                    self.assertEqual(item["id"], f"{i}-{j:02}")
                    self.assertEqual(item["quote"], index[key][3])
                    self.assertEqual(len(item["options"]), 4 if index[key][2]=="offen" else 3)
