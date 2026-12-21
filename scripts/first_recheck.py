"""Reproduce empty generations from snapshots in fresh contexts, outside the series."""
import numpy as np

from activation_steering.backend import Backend
from activation_steering.runs import ExperimentLock, _validate_snapshot, read_results, read_snapshot_config
from activation_steering.storage import atomic_json, read_json
from scripts.first_series import BASE, ROOT


def main():
    checks = []
    with ExperimentLock("empty-output-check"):
        for name, info in read_json(BASE / "verified.json").items():
            path = ROOT / "runs" / info["run"]
            empty = [r for r in read_results(path) if not r["response"].strip()]
            if not empty:
                continue
            with Backend(read_snapshot_config(path)) as backend:
                _, config, vectors = _validate_snapshot(path, backend)
                for row in empty:
                    layer = row["layer"]
                    result = backend.generate([{"role": "user", "content": row["prompt"]}],
                                              config, vectors.vectors.get(layer), layer, row["alpha"])
                    logits = np.ctypeslib.as_array(backend.model._ctx.get_logits(), shape=(backend.model.n_vocab(),))
                    best = int(logits.argmax())
                    checks.append(dict(study=name, run=path.name, result_id=row["result_id"],
                                       reproduced=result["output_token_ids"] == row["output_token_ids"],
                                       finite_final_logits=bool(np.isfinite(logits).all()),
                                       final_argmax=best, argmax_eog=bool(backend.llama.llama_vocab_is_eog(
                                           backend.model._model.vocab, best)), rerun=result))
    atomic_json(BASE / "empty_checks.json", {"checks": checks})
    print([(c["study"], c["result_id"], c["reproduced"], c["finite_final_logits"], c["argmax_eog"]) for c in checks])


if __name__ == "__main__":
    main()
