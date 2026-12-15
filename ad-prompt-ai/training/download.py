"""Download a pinned model or wheel with HTTP byte ranges."""
import argparse
import concurrent.futures
import re
import time
from pathlib import Path
from urllib.request import Request, urlopen


def open_range(url, start, end):
    request = Request(url, headers={"Range": f"bytes={start}-{end}", "User-Agent": "LocalModelSetup/1.0"})
    return urlopen(request, timeout=45)


def download(url, output, jobs):
    with open_range(url, 0, 0) as response:
        match = re.fullmatch(r"bytes 0-0/(\d+)", response.headers.get("Content-Range", ""))
        if response.status != 206 or not match:
            raise RuntimeError("The server did not support verified byte-range downloads.")
        total = int(match[1])
    if output.exists() and output.stat().st_size == total:
        return
    partial = output.with_suffix(output.suffix + ".ranges")
    output.parent.mkdir(parents=True, exist_ok=True)
    with partial.open("wb") as file:
        file.truncate(total)
    span = (total + jobs - 1) // jobs

    def section(start, end):
        for attempt in range(4):
            try:
                with open_range(url, start, end) as response, partial.open("r+b", buffering=0) as out:
                    if response.status != 206 or response.headers.get("Content-Range") != f"bytes {start}-{end}/{total}":
                        raise RuntimeError("The response did not match the requested range.")
                    out.seek(start)
                    remaining = end - start + 1
                    while remaining:
                        chunk = response.read(min(1024 * 1024, remaining))
                        if not chunk:
                            raise IOError("Incomplete range download")
                        out.write(chunk)
                        remaining -= len(chunk)
                return
            except (OSError, RuntimeError):
                if attempt == 3:
                    raise
                time.sleep(1 + attempt)

    print(f"Downloading {total / 1e9:.2f} GB with {jobs} ranges.", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(section, begin, min(total - 1, begin + span - 1)) for begin in range(0, total, span)]
        for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
            future.result()
            print(f"{i}/{len(futures)} ranges complete.", flush=True)
    partial.replace(output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("url")
    cli.add_argument("output", type=Path)
    cli.add_argument("--jobs", type=int, default=12)
    args = cli.parse_args()
    download(args.url, args.output, args.jobs)
