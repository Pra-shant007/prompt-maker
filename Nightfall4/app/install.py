"""Install verified downloads into this checkout only."""
import hashlib
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / ".nightfall"
CURL = Path(os.environ["SystemRoot"]) / "System32/curl.exe"
RELEASE = "https://github.com/ggml-org/llama.cpp/releases/download/b13665/"
REGISTRY = "https://registry.ollama.ai/v2/library/qwen3.5/blobs/sha256:"
MODELS = {
    "writer": (5629109120, "02d45dc1cf451ba2475ac33b301c2dd8f985abe4c182ce04a1f2f5bf0260278d"),
    "review": (2648593216, "a9d0a3e1d8c91732a3812becd31f8d4a8ff57414903f226306069f0437e2ac50"),
    "projector": (675569120, "e56a899b1540860385465756dd308c84417410b94dbc1c380adffd20a921ca60"),
}
WHEELS = [
    ("https://files.pythonhosted.org/packages/36/fa/8c9210162ca1b88529ab76b41ba02d433fd54fecaf6feb70ef9f124683f1/numpy-2.2.6-cp312-cp312-win_amd64.whl",
     "c1f9540be57940698ed329904db803cf7a402f3fc200bfe599334c9bd84a40b2"),
    ("https://files.pythonhosted.org/packages/f2/35/0858e9e71b36948eafbc5e835874b63e515179dc3b742cbe3d76bc683439/opencv_python_headless-4.12.0.88-cp37-abi3-win_amd64.whl",
     "86b413bdd6c6bf497832e346cd5371995de148e579b9774f8eba686dee3f5528"),
]
CPU = [("llama-b13665-bin-win-cpu-x64.zip", "9a0ff002897762f7b34addbd3db21062c21d794197024d5fc8156325374348be")]
CUDA = [
    ("llama-b13665-bin-win-cuda-12.4-x64.zip", "a154b602997dab54e2965456a836c2d85f0b2c6e687019fd12e14ba3aebd7a9b"),
    ("cudart-llama-bin-win-cuda-12.4-x64.zip", "8c79a9b226de4b3cacfd1f83d24f962d0773be79f1e7b75c6af4ded7e32ae1d6"),
]


def verified(path, digest):
    if not path.is_file():
        return False
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == digest


def fetch(url, digest, name, size=None):
    dest = STORE / name
    print("Checking", name)
    if verified(dest, digest):
        return dest
    part = STORE / (name + ".part")
    if part.exists() and size and part.stat().st_size >= size:
        if verified(part, digest):
            part.replace(dest)
            return dest
        part.unlink()
    cmd = [str(CURL), "-fSL", "--proto", "=https", "--progress-bar", "--retry", "3",
           "--connect-timeout", "30", "--speed-limit", "100", "--speed-time", "120",
           "-o", str(part), url]
    if part.exists():
        code = subprocess.call(cmd + ["-C", "-"])
        if code in (33, 36, 22):
            subprocess.run(cmd, check=True)
        elif code:
            raise RuntimeError(f"Download interrupted ({code}). Run INSTALL.cmd again.")
    else:
        subprocess.run(cmd, check=True)
    if not verified(part, digest):
        part.unlink()
        raise RuntimeError(f"SHA-256 mismatch for {name}. Run INSTALL.cmd again.")
    part.replace(dest)
    return dest


def gpu_memory():
    try:
        output = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=driver_version,memory.total", "--format=csv,noheader,nounits"],
            timeout=10, text=True)
        driver, memory = output.splitlines()[0].split(",")
        if int(driver.split(".")[0]) >= 551 and int(memory) >= 4096:
            return int(memory)
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        pass
    return 0


def main():
    memory = 0 if os.getenv("NIGHTFALL_CPU")=="1" else gpu_memory()
    print("GPU memory (MiB):", memory, "using", "CUDA" if memory else "CPU")
    paths = {}
    sources = [Path.home() / ".ollama/models/blobs", Path("D:/Ad-Prompt-Studio-Models/blobs")]
    if os.getenv("OLLAMA_MODELS"):
        sources.insert(0, Path(os.environ["OLLAMA_MODELS"]) / "blobs")
    for role, (size, digest) in MODELS.items():
        for folder in sources:
            candidate = folder / ("sha256-" + digest)
            if candidate.is_file() and candidate.stat().st_size == size and verified(candidate, digest):
                print("Reusing verified", role)
                paths[role] = str(candidate.resolve())
                break
    needed = 0
    for role, (size, _) in MODELS.items():
        if role in paths:
            continue
        dest = STORE / (role + ".gguf")
        part = STORE / (role + ".gguf.part")
        if not verified(dest,MODELS[role][1]):
            received = part.stat().st_size if part.exists() else 0
            needed += max(0, size - received)
    if shutil.disk_usage(STORE).free < needed + (3_500_000_000 if memory else 600_000_000):
        raise RuntimeError("Insufficient free space. Allow 14 GB for a new installation.")
    for url, digest in WHEELS:
        with zipfile.ZipFile(fetch(url, digest, url.split("/")[-1])) as z:
            z.extractall(STORE / "python/packages")
    engine = STORE / ("cuda" if memory else "cpu")
    for name, digest in CUDA if memory else CPU:
        with zipfile.ZipFile(fetch(RELEASE + name, digest, name)) as z:
            z.extractall(engine)
    for role, (size, digest) in MODELS.items():
        if role not in paths:
            paths[role] = fetch(REGISTRY + digest, digest, role + ".gguf", size).name
    paths["engine"] = str(next(engine.rglob("llama-server.exe")).parent.relative_to(STORE))
    paths["layers"] = [22, 99] if memory >= 6000 else [12, 22] if memory else [0, 0]
    importlib.invalidate_caches()
    import models
    from checks import test
    test()
    models.setup = paths
    for small in (True, False):
        print("Loading", "4B + vision" if small else "9B", "for local verification...")
        with models.reviewer(small, small):
            print("Server ready")
    (ROOT / "Results").mkdir(exist_ok=True)
    tmp = STORE / "verified.tmp"
    tmp.write_text(json.dumps(paths, indent=2), encoding="utf8")
    tmp.replace(STORE / "ready.json")
    print("Setup verified.")


if __name__ == "__main__":
    main()
