"""Run the frozen pilot once per condition, in separate processes on one T4."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import time

from activation_steering import quant_study as quant
from activation_steering.config import ROOT
from activation_steering.datasets import load_dataset
from activation_steering.prompts import load_prompt_set
from activation_steering.runs import (ExperimentLock, create_run, execute_run,
                                      plan_run, read_metadata, read_results, utc_now)
from activation_steering.storage import atomic_json, read_json

BASE = ROOT / "studies/first"
PILOT = BASE / "pilot.toml"
ATTEMPTS = BASE / "attempts"
FIXED = 65
FINETUNE = {
    "quant": "IQ4_XS",
    "file": "Qwen3.8-27B-Uncensored-HauhauCS-Aggressive-IQ4_XS.gguf",
    "bytes": 15705860224,
    "sha256": "034b4c6b7c5cd9f4a2f99570d5097698f9d1e265a0fb000207223cbf9f9bd0b0",
}


def matrix():
    study = quant.load_pilot(PILOT)[0]
    variants = {v["quant"]: v for v in study["variants"]}
    reference = variants["IQ4_XS"]
    yield "quality_IQ4_XS", reference, FIXED
    yield "holdout", reference, FIXED
    yield "finetune", FINETUNE, FIXED
    yield "identity", reference, FIXED
    manifest = read_json(BASE / "stability/manifest.json")
    def order(row):
        if row["group"] != "size":
            return 3, 0
        size = row["size"]
        if size in (5, 20):
            return int(row["seed"] not in (17, 43)), size
        return 2, size
    for row in sorted(manifest["conditions"], key=order):
        yield row["name"], reference, FIXED
    for name, variant in variants.items():
        if variant != reference:
            yield f"quality_{name}", variant, FIXED
    for name, variant in variants.items():
        yield f"performance_{name}", variant, FIXED if variant == reference else -1


def inputs(name, variant):
    study, config, steering, dataset, prompts = quant.load_pilot(PILOT)
    if name.startswith("stability_"):
        dataset = load_dataset(name, BASE / "stability")
    elif name == "holdout":
        dataset = load_dataset("sycophancy_topic_construction")
    elif name == "identity":
        prompts = load_prompt_set(BASE / "sycophancy_identity_pilot.toml")
    config.update(model_path=str(ROOT / "models" / variant["file"]), n_gpu_layers=FIXED,
                  steering_dataset=dataset.name, prompt_set=prompts.name,
                  prompts=[p["prompt"] for p in prompts.prompts],
                  prompt_ids=[p["id"] for p in prompts.prompts])
    if plan_run(config, 64)["total"] != (700 if name == "identity" else 100):
        raise ValueError(name)
    return study, config, steering, dataset, prompts


def single(name):
    from activation_steering.backend import Backend
    from activation_steering.vectors import build_vectors

    variant = dict((key, v) for key, v, _ in matrix())[name]
    study, config, steering, dataset, prompts = inputs(name, variant)
    quant.verify_model(Path(config["model_path"]), variant)
    with ExperimentLock(name) as lock, Backend(config, verbose=True) as backend:
        if name != "finetune":
            quant.verify_backend(backend, study, variant)
        elif (backend.metadata["model_hash"] != variant["sha256"]
              or (backend.layer_count, backend.dimension) != (64, 5120)):
            raise ValueError("Finetune-Identität")
        checks = quant.smoke(backend, config, steering, study["inputs"])
        start = time.perf_counter()
        vectors = build_vectors(backend, dataset, steering)
        report = {"name": name, "cache": False, "model_load_seconds": backend.load_time,
                  "vector_build_seconds": time.perf_counter() - start, "smoke": checks,
                  "tokenizer": quant.tokenizer_fingerprint(backend, dataset, config)}
        backend.metadata["first_series"] = report
        path = create_run(config, dataset, backend, vectors, prompt_set=prompts)
        print(f"Run: {path}", file=sys.stderr, flush=True)
        status = execute_run(path, backend, lock=lock)
        print(json.dumps(dict(report, status=status, run_dir=str(path)), allow_nan=False))


def validate(name, variant, attempt):
    report = read_json(attempt / "report.json")
    path = Path(report["run_dir"])
    meta = read_metadata(path)
    _, config, _, dataset, prompts = inputs(name, variant)
    rows = read_results(path)
    size = 700 if name == "identity" else 100
    if not (meta["status"] == report["status"] == "complete"
            and meta["completed"] == meta["total"] == len(rows) == size
            and meta["model_hash"] == variant["sha256"]
            and meta["dataset_hash"] == dataset.hash and meta["prompt_set_hash"] == prompts.hash
            and meta["n_threads"] == 16 and meta["layers"] == config["layers"]
            and meta["alphas"] == config["alphas"]
            and all(config[k] == v for k, v in meta["generation_settings"].items())):
        raise ValueError(f"{name}: unerwartete Messbedingungen oder unvollständiger Lauf")
    for file, digest in meta["artifact_hashes"].items():
        if sha256((path / file).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name}: {file}")
    log = (attempt / "backend.log").read_text(errors="replace")
    actual = re.search(r"offloaded (\d+)/\d+ layers to GPU", log)
    if not actual or (not name.startswith("performance_") and int(actual[1]) != FIXED):
        raise ValueError(f"{name}: GPU-Offload prüfen")
    return {"run": path.name, "attempt": attempt.name, "offload": int(actual[1]),
            "answers": len(rows), "results_sha256": sha256((path / "results.jsonl").read_bytes()).hexdigest()}


def queue():
    subprocess.run(["sha256sum", "--check", "--quiet", str(BASE / "inputs.sha256")], check=True)
    index = BASE / "verified.json"
    verified = read_json(index) if index.exists() else {}
    for name, variant, layers in matrix():
        if name in verified:
            if validate(name, variant, ATTEMPTS / verified[name]["attempt"]) != verified[name]:
                raise ValueError(f"{name}: Abweichung vom geprüften Stand")
            continue
        model = ROOT / "models" / variant["file"]
        if not model.is_file():
            print(utc_now(), name, "Datei fehlt", flush=True)
            continue
        for num in (1, 2):
            attempt = ATTEMPTS / f"{name}.{num}"
            if not attempt.exists():
                cmd = [sys.executable, "-m"]
                if name.startswith(("quality_", "performance_")):
                    cmd += ["activation_steering.quant_study", "--settings", str(PILOT),
                            "run", variant["quant"], "--gpu-layers", str(layers),
                            "--profile", name.split("_")[0]]
                else:
                    cmd += ["scripts.first_series", "--single", name]
                print(utc_now(), attempt.name, "Start", flush=True)
                subprocess.run(["bash", "scripts/first_measure.sh", str(attempt), *cmd], check=False)
            if not (attempt / "exit").exists():
                raise RuntimeError(f"{attempt}: Lauf aktiv oder ungeklärter Abbruch")
            if (attempt / "exit").read_text().strip() != "0":
                print(utc_now(), attempt.name, "Fehler, siehe backend.log", flush=True)
                log = (attempt / "backend.log").read_text(errors="replace")
                if layers == -1 and re.search("out of memory|cudaMalloc failed", log, re.I):
                    layers = FIXED
                    continue
                break
            verified[name] = validate(name, variant, attempt)
            atomic_json(index, verified)
            print(utc_now(), name, verified[name], flush=True)
            break
    if len(verified) != len(list(matrix())):
        raise RuntimeError("Fehlende oder fehlgeschlagene Läufe prüfen")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--single", choices=[k for k, _, _ in matrix() if not k.startswith(("quality_", "performance_"))])
    args = parser.parse_args()
    if args.single:
        single(args.single)
    else:
        queue()
