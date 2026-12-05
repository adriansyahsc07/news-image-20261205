#!/usr/bin/env python3
"""Copy the finished front page into the grader's output folder.

The entry image is prebuilt and sits next to this file as entry.png.
This program only copies it to the folder named by MAKEFUN_OUTPUT_DIR
(or /output when that variable is unset) and checks the copy by
comparing SHA-256 hashes, so a corrupted copy can never pass silently.
Standard library only.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path


def sha256_of(path):
    """Return the hex SHA-256 of a file, streamed in 64 KiB chunks.

    Streaming keeps memory use flat no matter how large the image is,
    so the check stays cheap even if the entry grows.
    """
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print("entry.png is missing next to main.py", file=sys.stderr)
        return 1

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.png"

    shutil.copyfile(source, target)

    # Verify the copy before reporting success: compare the hashes of
    # the source and the copy, and also confirm the copy's size, so a
    # truncated write is caught even if the hash check were skipped.
    if target.stat().st_size != source.stat().st_size:
        print("size mismatch: copy of entry.png is not identical",
              file=sys.stderr)
        return 1
    if sha256_of(source) != sha256_of(target):
        print("hash mismatch: copy of entry.png is not identical",
              file=sys.stderr)
        return 1

    print(f"entry.png copied to {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
