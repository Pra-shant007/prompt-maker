"""Stage compatible training wheels for a local offline install."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

from packaging.tags import sys_tags
from packaging.utils import parse_wheel_filename

from download import download

HERE = Path(__file__).resolve().parent
WHEELS = HERE / "wheels"
PACKAGES = {
    "transformers": "4.53.3", "peft": "0.16.0", "accelerate": "1.8.1",
    "bitsandbytes": "0.49.2", "huggingface-hub": "0.34.4", "tokenizers": "0.21.4",
    "numpy": "2.2.6", "sympy": "1.14.0", "setuptools": "80.9.0", "networkx": "3.4.2",
    "gguf": None, "psutil": None, "safetensors": None, "regex": "2025.7.34", "pyyaml": None,
    "packaging": None, "tqdm": None, "requests": None, "certifi": None, "idna": None,
    "urllib3": None, "charset-normalizer": None, "colorama": None, "typing-extensions": None,
    "filelock": None, "fsspec": None, "jinja2": None, "markupsafe": None, "mpmath": "1.3.0",
}
TAGS = {tag:index for index, tag in enumerate(sys_tags())}


def stage(name, version):
    endpoint = "https://pypi.org/pypi/" + name + ("/" + version if version else "") + "/json"
    with urlopen(endpoint, timeout=30) as response:
        metadata = json.load(response)
    matches = []
    for candidate in metadata["urls"]:
        filename = candidate["filename"]
        if not filename.endswith(".whl") or candidate.get("yanked"):
            continue
        _, _, _, tags = parse_wheel_filename(filename)
        compatible = [TAGS[tag] for tag in tags if tag in TAGS]
        if compatible:
            matches.append((min(compatible), filename, candidate))
    if not matches:
        raise RuntimeError(f"No compatible wheel for {name}")
    _, filename, wheel = min(matches)
    path = WHEELS / filename
    if not path.exists():
        jobs = 8 if wheel["size"] >= 5_000_000 else 2
        download(wheel["url"], path, jobs)
    with path.open("rb") as handle:
        digest = sha256()
        for chunk in iter(lambda:handle.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != wheel["digests"]["sha256"]:
        raise RuntimeError(f"SHA-256 mismatch for {filename}")
    print(f"Verified {filename}", flush=True)


if __name__ == "__main__":
    WHEELS.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        for task in [pool.submit(stage, package, version) for package, version in PACKAGES.items()]:
            task.result()
