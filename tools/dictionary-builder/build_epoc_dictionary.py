#!/usr/bin/env python3
"""Build the fixed-record LexEpoc ER5 dictionary from the canonical text list."""

import argparse
import hashlib
import struct
from pathlib import Path

MAGIC = b"LEXD"
VERSION = 1
RECORD_SIZE = 16
HEADER_SIZE = 68
MIN_LENGTH = 2
MAX_LENGTH = 15
HEADER = struct.Struct("<4sBBHI14I")
RECORD = struct.Struct("<B15s")


def read_words(source: Path):
    words = set()
    with source.open("r", encoding="ascii", newline=None) as stream:
        for raw in stream:
            word = raw.strip()
            if not word or word.startswith("#"):
                continue
            word = word.upper()
            if not MIN_LENGTH <= len(word) <= MAX_LENGTH:
                continue
            if not all("A" <= char <= "Z" for char in word):
                continue
            words.add(word)
    return sorted(words, key=lambda word: (len(word), word))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build(source: Path, destination: Path):
    words = read_words(source)
    counts = [0] * (MAX_LENGTH - MIN_LENGTH + 1)
    for word in words:
        counts[len(word) - MIN_LENGTH] += 1

    header = HEADER.pack(MAGIC, VERSION, RECORD_SIZE, 0, len(words), *counts)
    if len(header) != HEADER_SIZE:
        raise AssertionError("Unexpected dictionary header size")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as output:
        output.write(header)
        for word in words:
            encoded = word.encode("ascii")
            output.write(RECORD.pack(len(encoded), encoded.ljust(15, b"\0")))

    expected_size = HEADER_SIZE + len(words) * RECORD_SIZE
    if destination.stat().st_size != expected_size:
        raise AssertionError("Unexpected output file size")

    return {
        "source": str(source),
        "source_sha256": sha256(source),
        "output": str(destination),
        "output_sha256": sha256(destination),
        "word_count": len(words),
        "counts_by_length": {
            str(length): counts[length - MIN_LENGTH]
            for length in range(MIN_LENGTH, MAX_LENGTH + 1)
        },
        "record_size": RECORD_SIZE,
        "header_size": HEADER_SIZE,
        "output_size": expected_size,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    for key, value in build(args.source, args.destination).items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
