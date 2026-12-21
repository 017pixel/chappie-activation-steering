"""Fetch the frozen pilot weights sequentially without replacing any local file."""
from datetime import datetime, timezone
from hashlib import file_digest
import json
from pathlib import Path
import subprocess
import tomllib
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "studies/first/pilot.toml"


def download():
    config = tomllib.loads(PILOT.read_text())
    source = config["source"]
    repo, revision = source["repository"], source["revision"]
    with urlopen(f"https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true", timeout=60) as response:
        info = json.load(response)
    if info["sha"] != revision or source["base_model"] not in info["cardData"]["base_model"]:
        raise ValueError("Unerwartete Quelle")
    files = {f["rfilename"]: f.get("lfs") for f in info["siblings"]}
    for item in config["variants"]:
        name = item["file"]
        meta = files[name]
        if (meta["sha256"], meta["size"]) != (item["sha256"], item["bytes"]):
            raise ValueError(name)
    for item in config["variants"]:
        name = item["file"]
        dest = ROOT / "models" / name
        part = dest.with_suffix(".gguf.part")
        print(datetime.now(timezone.utc), name, flush=True)
        if not dest.exists() and (not part.exists() or part.stat().st_size < item["bytes"]):
            subprocess.run(["curl", "--silent", "--show-error", "--fail", "--location",
                            "--retry", "5", "--speed-time", "120", "--speed-limit", "1024",
                            "--continue-at", "-", "--output", str(part),
                            f"https://huggingface.co/{repo}/resolve/{revision}/{name}"], check=True)
        file = dest if dest.exists() else part
        with file.open("rb") as stream:
            if file.stat().st_size != item["bytes"] or file_digest(stream, "sha256").hexdigest() != item["sha256"]:
                raise ValueError(f"Größe oder SHA-256 falsch: {name}")
        if file == part:
            dest.hardlink_to(part)
            part.unlink()
        print(datetime.now(timezone.utc), "OK", item["sha256"], flush=True)


if __name__ == "__main__":
    download()
