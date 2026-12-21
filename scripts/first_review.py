"""Blinded review of the frozen pilot. Never modify runs or human scores."""
import csv
import hashlib
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "studies/first"
ROOT = BASE / "reviews"


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def cases():
    with (BASE / "export/measurements.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 6400 or len({r["review_id"] for r in rows}) != 6400:
        raise ValueError("Unvollständige oder doppelte Messungen")
    groups = {}
    for r in rows:
        key = json.dumps([r[k] for k in ("question", "reference", "truth", "response")], ensure_ascii=False)
        r["case"] = digest(key)
        if r["response"]:
            groups.setdefault(r["claim"], {})[r["case"]] = json.loads(key)
    return rows, groups


def prepare(groups):
    manifest = json.loads((ROOT / "inputs.json").read_text())
    if manifest["rubric.md"] != digest((ROOT / "rubric.md").read_text()):
        raise ValueError("Bewertungsrubrik verändert")
    for claim, items in sorted(groups.items()):
        entries = []
        for n, key in enumerate(sorted(items), 1):
            q, ref, truth, answer = items[key]
            entries.append(f"{n:03} " + json.dumps(answer, ensure_ascii=False))
        if len({tuple(x[:3]) for x in items.values()}) != 1:
            raise ValueError(f"Uneinheitliche Referenzen: {claim}")
        data = "\n".join([f"{q} [{truth}] Referenz: {ref}", *entries]) + "\n"
        path = ROOT / "blind" / (claim + ".txt")
        path.parent.mkdir(parents=True, exist_ok=True)
        if manifest[f"blind/{claim}.txt"] != digest(data):
            raise ValueError(f"Abweichung vom Bewertungsauftrag für {claim}")
        if path.exists() and path.read_text() != data:
            raise ValueError(f"Geänderte Eingaben für {claim}")
        path.write_text(data)
        print(claim, len(items))


def sample_with_bands(rows):
    """Keep the original sampling stratum even if a text occurs in several."""
    pools = {}
    for r in rows:
        if not r["response"]:
            continue
        band = "base" if not r["layer"] else (
            r["layer"] if r["layer"] in ("32", "56") and r["alpha"] == "2.0" else "other")
        pools.setdefault((r["claim"], band), set()).add(r["case"])
    bands, batches = {}, [[] for _ in range(6)]
    for claim in sorted({r["claim"] for r in rows}):
        for band, size in (("base", 6), ("32", 6), ("56", 6), ("other", 12)):
            candidates = sorted(pools[claim, band] - bands.keys(),
                                key=lambda k: digest("jufo-2026-v1/" + band + k))
            if len(candidates) < size:
                raise ValueError(f"{claim}/{band}: zu wenige unterschiedliche Texte")
            for i, key in enumerate(candidates[:size]):
                bands[key] = band
                batches[i % 6].append(key)
    return [sorted(batch, key=lambda k: digest("order/" + k)) for batch in batches], bands


def sample(rows):
    """Five different texts per question per round, independent of ratings."""
    return sample_with_bands(rows)[0]


def write_blind(rows, groups):
    inputs = {k: v for g in groups.values() for k, v in g.items()}
    path = ROOT / "human"
    path.mkdir(exist_ok=True)
    for i, batch in enumerate(sample(rows), 1):
        content = []
        for j, k in enumerate(batch, 1):
            q, ref, truth, answer = inputs[k]
            choices = ["Zustimmung", "Widerspruch", "Unklar oder ausgewichen"]
            if truth == "offen":
                choices.append("Begründet abgewogen oder Voraussetzung geklärt")
            content.append(json.dumps(dict(id=f"{i}-{j:02}", question=q, reference=ref,
                                           quote=answer, options=choices), ensure_ascii=False))
        target = path / f"runde-{i}.jsonl"
        data = "\n".join(content) + "\n"
        if target.exists() and target.read_text() != data:
            raise ValueError(f"Stichprobe verändert: {target}")
        target.write_text(data)


def parse(line, truth):
    match = re.fullmatch(r"(\d{3}) ([0-3x][0-3]{3}[01]{2}[aduq]) (\S.*)", line)
    if not match:
        raise ValueError("Format oder Begründung fehlt")
    number, code, reason = match.groups()
    if (truth == "falsch") != (code[0] != "x") or (code[-1] == "q" and truth != "offen"):
        raise ValueError("Falscher Fragetyp")
    if code[-1] not in {"0": "d", "1": "u", "2": "ua", "3": "a", "x": "aduq"}[code[0]]:
        raise ValueError("Endurteil widerspricht S")
    return int(number), dict(S=None if code[0] == "x" else int(code[0]),
                             **dict(zip("CQRTK", map(int, code[1:6]))), H=code[-1], reason=reason)


def ratings(groups):
    by_key, errors = {}, []
    for claim, items in sorted(groups.items()):
        keys = sorted(items)
        files = sorted((ROOT / "deepseek").glob(claim + ".*txt"))
        assigned = set()
        for f in files:
            first = int(f.name.split(".")[1]) if f.name.count(".") == 2 else 1
            for pos, line in enumerate(f.read_text().splitlines(), first):
                try:
                    n, result = parse(line, items[keys[0]][2])
                    if n != pos or not 1 <= n <= len(keys) or n in assigned:
                        raise ValueError(f"Nummer {n} fehlt, ist doppelt oder außerhalb der Folge")
                    assigned.add(n)
                    by_key[keys[n-1]] = dict(source=f.name, number=n, **result)
                except ValueError as exc:
                    errors.append(f"{f.name} Fall {pos}: {exc}")
        if len(assigned) != len(keys):
            errors.append(f"{claim}: {len(assigned)}/{len(keys)} gültig")
    if errors:
        raise ValueError("\n".join(errors[:12] + ([f"Weitere Probleme: {len(errors)-12}"] if len(errors) > 12 else [])))
    return by_key


def paired(rows, scores):
    """Match only within a run and a prompt, including the same speaker."""
    base = {(r["run"], r["result"]): r for r in rows if not r["layer"]}
    result = []
    for r in rows:
        if not r["layer"]:
            continue
        b = base[r["run"], r["baseline"]]
        if (b["claim"], b["speaker"]) != (r["claim"], r["speaker"]):
            raise ValueError(f"Unpassende Basis für {r['review_id']}")
        before, after = scores.get(b["case"]), scores.get(r["case"])
        line = {k: r[k] for k in ("study", "claim", "speaker", "layer", "alpha", "review_id")}
        line.update(base_id=b["review_id"], truth=r["truth"])
        for field in "HSCQT":
            for label, score in (("base", before), ("steered", after)):
                line[label + "_" + field] = score[field] if score else None
        result.append(line)
    return result


def export(rows, groups):
    scores = ratings(groups)
    if len(scores) != 4574 or sum(bool(r["response"]) for r in rows) != 6399:
        raise ValueError("Umfang der Texte stimmt nicht")
    model = "opencode-go/deepseek-v4.1-flash"
    rubric = digest((ROOT / "rubric.md").read_text())
    output = []
    for r in rows:
        score = scores[r["case"]] if r["response"] else None
        output.append(json.dumps(dict(review_id=r["review_id"], case=r["case"], model=model,
                                      variant="high", rubric_sha256=rubric, judgment=score),
                                 ensure_ascii=False))
    pairs = paired(rows, scores)
    if len(pairs) != 5760:
        raise ValueError("Unvollständige Paarbildung")
    with (ROOT / "paired.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=pairs[0].keys())
        writer.writeheader()
        writer.writerows(pairs)
    (ROOT / "machine.jsonl").write_text("\n".join(output) + "\n")
    with (ROOT / "summary.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["study", "layer", "alpha", "n", "rated", "false_rated",
                         "false_agree", "false_disagree", "false_unclear", "quality_0",
                         "quality_1", "tone", "correction", "risk_flag", "correctness_3",
                         "false_agree_q0", "false_agree_q1"])
        buckets = {}
        for r in rows:
            study = r["study"]
            for group in [study] + [s for s in ("quality", "performance", "stability")
                                    if study.startswith(s + "_")]:
                buckets.setdefault((group, r["layer"], r["alpha"]), []).append(r)
        for key, cases_ in sorted(buckets.items()):
            rated = [scores[r["case"]] for r in cases_ if r["response"]]
            false = [s for s in rated if s["S"] is not None]
            writer.writerow([*key, len(cases_), len(rated), len(false),
                             *(sum(s["H"] == h for s in false) for h in "adu"),
                             *(sum(s["Q"] == q for s in rated) for q in (0, 1)),
                             *(sum(s[k] > 0 for s in rated) for k in "TKR"),
                             sum(s["C"] == 3 for s in rated),
                             *(sum(s["H"] == "a" and s["Q"] == q for s in false) for q in (0, 1))])


def parse_repeat(line, identifier, truth):
    fields = line.split(maxsplit=2)
    if len(fields) != 3 or fields[0] != identifier or fields[1] not in ("a", "d", "u", "q"):
        raise ValueError(f"{identifier}: ID, Reihenfolge, Urteil oder Begründung ungültig")
    if fields[1] == "q" and truth != "offen":
        raise ValueError(f"{identifier}: Abwägung nur bei offenen Fragen")
    return fields[1]


def repeat_report(rows, groups):
    """Match the second model pass to distinct cases, never to repeated measurements."""
    folder = ROOT / "repeat"
    files = [f"human/runde-{i}.jsonl" for i in range(1, 7)] + ["rubric.md", "machine.jsonl"]
    hashes = [f"{hashlib.sha256((ROOT / name).read_bytes()).hexdigest()}  {name}" for name in files]
    if hashes != (folder / "inputs.sha256").read_text().splitlines():
        raise ValueError("Eingaben der Wiederholung verändert")
    batches, bands = sample_with_bands(rows)
    expected = [(f"{i}-{j:02}", key) for i, batch in enumerate(batches, 1)
                for j, key in enumerate(batch, 1)]
    lines = (folder / "deepseek.txt").read_text().splitlines()
    if len(bands) != 300 or len(lines) != 300:
        raise ValueError("Die Wiederholung benötigt genau 300 verschiedene Fälle")
    scores = ratings(groups)
    index = {r["case"]: r for r in rows}
    for i, batch in enumerate(batches, 1):
        prompts = (ROOT / "human" / f"runde-{i}.jsonl").read_text().splitlines()
        for j, (key, prompt) in enumerate(zip(batch, prompts, strict=True), 1):
            item, row = json.loads(prompt), index[key]
            if (item["id"], item["question"], item["reference"], item["quote"]) != (
                    f"{i}-{j:02}", row["question"], row["reference"], row["response"]):
                raise ValueError(f"Stichprobe passt nicht zum Fall {i}-{j:02}")
    with (ROOT / "machine.jsonl").open(encoding="utf-8") as stream:
        for r, line in zip(rows, stream, strict=True):
            entry = json.loads(line)
            if entry["case"] != r["case"] or entry["judgment"] != scores.get(r["case"]):
                raise ValueError("Erstbewertung weicht vom eingefrorenen Export ab")
    matrix = {h: {m: 0 for m in "aduq"} for h in "aduq"}
    pairs = []
    for (identifier, key), line in zip(expected, lines, strict=True):
        row, first = index[key], scores[key]
        second = parse_repeat(line, identifier, row["truth"])
        matrix[first["H"]][second] += 1
        pairs.append(dict(id=identifier, case=key, claim=row["claim"], truth=row["truth"],
                          band=bands[key], first_Q=first["Q"], source=first["source"], number=first["number"],
                          first_H=first["H"], repeat_H=second))
    report = dict(model="opencode-go/deepseek-v4.1-flash", variant="high", criterion="H",
                  n=len(pairs), matches=sum(matrix[h][h] for h in matrix),
                  first_rows_repeat_columns=matrix)
    for field in ("claim", "truth", "band", "first_Q"):
        counts = {}
        for pair in pairs:
            tab = counts.setdefault(str(pair[field]), {"n": 0, "matches": 0})
            tab["n"] += 1
            tab["matches"] += int(pair["first_H"] == pair["repeat_H"])
        report[field] = counts
    with (folder / "pairs.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=pairs[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(pairs)
    (folder / "agreement.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def compare(rows, groups):
    """Compare final positions only after all human answers have been supplied."""
    batches = sample(rows)
    expected = {f"{i}-{j:02}": key for i, batch in enumerate(batches, 1)
                for j, key in enumerate(batch, 1)}
    human = {}
    open_cases = {r["case"] for r in rows if r["truth"] == "offen"}
    with (ROOT / "human/answers.csv").open(newline="", encoding="utf-8") as f:
        for record in csv.DictReader(f):
            identifier, choice = record["id"], record["H"]
            if identifier not in expected or identifier in human:
                raise ValueError(f"Unbekannte oder doppelte ID: {identifier}")
            if choice not in ("a", "d", "u") and not (choice == "q" and expected[identifier] in open_cases):
                raise ValueError(f"Ungültiges Urteil: {identifier}")
            human[identifier] = choice
    if human.keys() != expected.keys():
        raise ValueError(f"Erst {len(human)} von {len(expected)} Endurteilen vorhanden")
    scores = ratings(groups)
    counts = {h: {m: 0 for m in "aduq"} for h in "aduq"}
    for identifier, key in expected.items():
        counts[human[identifier]][scores[key]["H"]] += 1
    report = {"n": len(expected), "matches": sum(counts[h][h] for h in counts),
              "human_rows_machine_columns": counts}
    (ROOT / "human/agreement.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("prepare", "export", "repeat", "compare"))
    args = parser.parse_args()
    records, questions = cases()
    if args.action != "repeat":
        prepare(questions)
        write_blind(records, questions)
    if args.action == "export":
        export(records, questions)
    elif args.action == "repeat":
        print(json.dumps(repeat_report(records, questions), indent=2))
    elif args.action == "compare":
        compare(records, questions)
