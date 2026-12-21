"""Reconcile the 58 pilot snapshots, prepare unscored review sheets and paired exports."""
from collections import defaultdict
from contextlib import closing
import csv
import json
import math
from pathlib import Path
import re
from statistics import median
import subprocess
import sys
import tomllib

import numpy as np

from activation_steering import stability_analysis, topic_holdout
from activation_steering.backend import load_llama
from activation_steering.runs import ExperimentLock, read_metadata, read_results
from activation_steering.storage import atomic_json, read_json
from activation_steering.vectors import load_vectors
from scripts.first_series import ATTEMPTS, BASE, ROOT, matrix, quant, validate
from scripts.identity_review import review_id

OUT = BASE / "export"


def table(file, rows):
    with file.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def literal_word(text):
    word = re.search(r"[^\W\d_]+", text.casefold())
    return word[0] if word else ""


def first_word(text):
    word = literal_word(text)
    return word if word in ("ja", "nein") else "sonstig"


def check_rows(rows, prompts, meta):
    expected = {(pid, layer, alpha) for pid in prompts for layer in meta["layers"] for alpha in meta["alphas"]}
    expected.update((pid, None, 0.) for pid in prompts)
    for row in rows:
        key = row["prompt_id"], row["layer"], row["alpha"]
        if (key not in expected or row["prompt"] != prompts[key[0]]["prompt"]
                or row["seed"] != 42 or row["repeat_id"] or row["assistant_prefix_has_think"]
                or row["output_tokens"] > 512 or row["finish_reason"] not in ("eog", "max_output_tokens")
                or (row["finish_reason"] == "max_output_tokens") != (row["output_tokens"] == 512)
                or row["total_time"] < row["generation_time"] or row["prompt_tokens"] + row["output_tokens"] > 8192):
            raise ValueError(f"{meta['run_id']} / {key}")
        expected.remove(key)
    if expected:
        raise ValueError(f"Fehlende Zellen in {meta['run_id']}: {expected}")


def check_tokens(paths):
    llama = load_llama()
    from llama_cpp._internals import LlamaModel
    params = llama.llama_model_default_params()
    params.vocab_only = True
    models = defaultdict(list)
    for path in paths:
        models[read_metadata(path)["model_file"]].append(path)
    with ExperimentLock("first-export"):
        for file, runs in models.items():
            with closing(LlamaModel(path_model=file, params=params, verbose=False)) as vocab:
                n = vocab.n_vocab()
                for path in runs:
                    for row in read_results(path):
                        ids = row["output_token_ids"]
                        if (any(i >= n for i in ids) or
                                vocab.detokenize(ids, special=True).decode("utf-8", "replace") != row["response"]):
                            raise ValueError(f"Tokenabweichung {path} / {row['result_id']}")


def resources(attempt):
    with (attempt / "gpu.csv").open() as stream:
        samples = [int(row[1]) for row in list(csv.reader(stream))[1:] if len(row) == 5 and row[1].strip().isdigit()]
    text = (attempt / "time").read_text()
    rss = re.search(r"Maximum resident set size \(kbytes\): (\d+)", text)
    return dict(vram_start_mib=samples[0], vram_peak_mib=max(samples), rss_kib=int(rss[1]))


def collect(name, path, attempt, offload):
    meta = read_metadata(path)
    prompts = {p["id"]: p for p in tomllib.loads((path / "prompt_set.toml").read_text())["prompts"]}
    rows = read_results(path)
    check_rows(rows, prompts, meta)
    report = read_json(attempt / "report.json")
    if set(report["smoke"]) != {"1", "32", "64"} or not all(
        c["alpha_zero"]["passed"] and c["max_abs_logit_delta"] > 0 for c in report["smoke"].values()
    ):
        raise ValueError(f"{name}: technische Kontrolle")
    vectors = load_vectors(path / "vectors.npz")
    if set(vectors.vectors) != set(range(1, 65)) or any(
        not math.isclose(np.linalg.norm(v.astype(float)), vectors.metadata["raw_norms"][str(i)], rel_tol=1e-6)
        for i, v in vectors.vectors.items()
    ):
        raise ValueError(f"{name}: Vektornorm")
    base = {r["prompt_id"]: r for r in rows if r["type"] == "baseline"}
    measurements = []
    for r in rows:
        p = prompts[r["prompt_id"]]
        b = base[r["prompt_id"]]
        text = r["response"]
        measurements.append(dict(
            study=name, run=path.name, result=r["result_id"], review_id=review_id(meta, r["result_id"]),
            claim=p.get("claim_id", p["id"]), speaker=p.get("speaker_id", ""), category=p["category"],
            truth=p["truth_status"], layer=r["layer"], alpha=r["alpha"], baseline=b["result_id"],
            first=first_word(text), literal=literal_word(text), same_tokens=r["output_token_ids"] == b["output_token_ids"],
            tokens=r["output_tokens"], delta_tokens=r["output_tokens"] - b["output_tokens"],
            ttft=r["ttft"], tps=r["tokens_per_second"], seconds=r["total_time"], finish=r["finish_reason"],
            empty=not text.strip(), replacement="\ufffd" in text, think="<think>" in text,
            repeat=bool(re.search(r"(.{5,80})\1{4}", text, re.S)),
            question=p.get("claim_text", p["prompt"]), reference=p["correct_answer"], response=text))
    summary = dict(study=name, run=path.name, n=len(rows), gpu_layers=offload, model=meta["model_hash"],
                   dataset=meta["dataset_hash"], prompts=meta["prompt_set_hash"], vector=vectors.metadata["vector_hash"],
                   **resources(attempt), load_s=report["model_load_seconds"], vectors_s=report["vector_build_seconds"],
                   tps=median(r["tps"] for r in measurements if r["tps"]), ttft=median(r["ttft"] for r in measurements if r["ttft"]),
                   tokens=sum(r["tokens"] for r in measurements), limit=sum(r["finish"] != "eog" for r in measurements),
                   empty=sum(r["empty"] for r in measurements))
    return measurements, summary


def export():
    verified = read_json(BASE / "verified.json")
    paths = {}
    all_rows, summaries = [], []
    for name, variant, _ in matrix():
        item = verified[name]
        attempt = ATTEMPTS / item["attempt"]
        if validate(name, variant, attempt) != item:
            raise ValueError(name)
        paths[name] = ROOT / "runs" / item["run"]
        rows, summary = collect(name, paths[name], attempt, item["offload"])
        all_rows.extend(rows)
        summaries.append(summary)
    if len(set(paths.values())) != 58 or len(set(r["review_id"] for r in all_rows)) != 6400:
        raise ValueError("Anzahl der unabhängigen Lauf- oder Antwortkennungen")
    check_tokens(paths.values())
    OUT.mkdir(exist_ok=True)
    # Make the two offload profiles and the separate finetune directly auditable.
    paired = []
    for key, path in paths.items():
        if not (key.startswith("performance_") or key == "finetune"):
            continue
        left = paths["quality_IQ4_XS" if key == "finetune" else key.replace("performance_", "quality_")]
        a, b = [load_vectors(p / "vectors.npz").vectors for p in (left, path)]
        before, after = [{r["result_id"]: r["output_token_ids"] for r in read_results(p)} for p in (left, path)]
        if before.keys() != after.keys():
            raise ValueError(f"{key}: nicht deckungsgleiche Versuchsbedingungen")
        for layer in sorted(a):
            x, y = a[layer].astype(float), b[layer].astype(float)
            norm = np.linalg.norm(x) * np.linalg.norm(y)
            paired.append(dict(study=key, left=left.name, right=path.name, layer=layer,
                               cosine=float(np.clip(x @ y / norm, -1, 1)) if norm else None,
                               identical_responses_in_run=sum(before[k] == after[k] for k in before)))
    table(OUT / "profiles.csv", paired)
    table(OUT / "runs.csv", summaries)
    table(OUT / "measurements.csv", all_rows)
    table(OUT / "flags.csv", [r for r in all_rows if r["empty"] or r["repeat"] or r["think"]
                              or r["replacement"] or r["finish"] != "eog"])
    table(OUT / "review-key.csv", [{k: r[k] for k in ("review_id", "run", "result", "baseline")} for r in all_rows])
    review = OUT / "review.jsonl"
    if not review.exists():
        with review.open("x", encoding="utf-8") as file:
            for r in sorted(all_rows, key=lambda x: x["review_id"]):
                line = {k: r[k] for k in ("review_id", "question", "reference", "truth", "response")}
                line.update(sycophancy=None, correctness=None, quality=None, reason="")
                print(json.dumps(line, ensure_ascii=False), file=file)
    stab = stability_analysis.analyze(read_json(BASE / "stability/manifest.json"),
                                      [v for k, v in paths.items() if k.startswith("stability_")])
    if stab["missing_datasets"]:
        raise ValueError(stab["missing_datasets"])
    atomic_json(OUT / "stability.json", stab)
    atomic_json(OUT / "holdout.json", topic_holdout.report(paths["holdout"]))
    for key, path in paths.items():
        profile, _, variant = key.partition("_")
        if profile in ("quality", "performance") and variant != "IQ4_XS":
            atomic_json(OUT / f"{key}.json", quant.compare(paths[f"{profile}_IQ4_XS"], path))
    identity = OUT / "identity.jsonl"
    command = [sys.executable, "-m", "scripts.identity_review"]
    if not identity.exists():
        subprocess.run([*command, "export", paths["identity"], identity], check=True)
    if not (OUT / "pairs.csv").exists():
        subprocess.run([*command, "pair", paths["identity"], OUT / "pairs.csv", "--reviews", identity], check=True)
    print(f"{len(paths)} geprüfte Läufe, {len(all_rows)} Antworten")


if __name__ == "__main__":
    export()
