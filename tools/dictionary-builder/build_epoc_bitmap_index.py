#!/usr/bin/env python3
"""Build a compact positional bitmap companion index for a LEXD dictionary.

The index is deliberately separate from LEXD. Bitmaps are stored by word
length, then position, then letter A-Z, then little-endian 32-bit bitmap word.
"""
import argparse
import binascii
import struct
from pathlib import Path

LEXD_MAGIC = b"LEXD"
LEXD_VERSION = 1
LEXD_HEADER_SIZE = 68
LEXD_RECORD_SIZE = 16
MIN_LENGTH = 2
MAX_LENGTH = 15

INDEX_MAGIC = b"LEXI"
INDEX_VERSION = 1
DESCRIPTOR = struct.Struct("<III")
PREFIX = struct.Struct("<4sHHIIII")
HEADER_SIZE = PREFIX.size + (MAX_LENGTH - MIN_LENGTH + 1) * DESCRIPTOR.size
UINT32 = struct.Struct("<I")


def read_lexd(path):
    """Read and validate a LEXD v1 file, returning ordered length buckets."""
    data = Path(path).read_bytes()
    if len(data) < LEXD_HEADER_SIZE:
        raise ValueError("LEXD file is shorter than its header")
    if data[:4] != LEXD_MAGIC or data[4] != LEXD_VERSION:
        raise ValueError("Unsupported LEXD signature or version")
    if data[5] != LEXD_RECORD_SIZE or data[6:8] != b"\0\0":
        raise ValueError("Unsupported LEXD record layout")
    word_count = struct.unpack_from("<I", data, 8)[0]
    counts = list(struct.unpack_from("<14I", data, 12))
    if sum(counts) != word_count:
        raise ValueError("LEXD length counts do not sum to word count")
    if len(data) != LEXD_HEADER_SIZE + word_count * LEXD_RECORD_SIZE:
        raise ValueError("LEXD file size does not match its header")

    buckets = {}
    record_index = 0
    for length in range(MIN_LENGTH, MAX_LENGTH + 1):
        count = counts[length - MIN_LENGTH]
        bucket = []
        previous = None
        for _ in range(count):
            offset = LEXD_HEADER_SIZE + record_index * LEXD_RECORD_SIZE
            record_length = data[offset]
            letters = data[offset + 1:offset + 16]
            if record_length != length:
                raise ValueError("LEXD records are not in declared length buckets")
            word_bytes = letters[:length]
            if any(ch < 65 or ch > 90 for ch in word_bytes):
                raise ValueError("LEXD record contains a non A-Z character")
            if any(letters[length:]):
                raise ValueError("LEXD record has nonzero padding")
            if previous is not None and word_bytes <= previous:
                raise ValueError("LEXD bucket is not strictly alphabetical")
            bucket.append(word_bytes)
            previous = word_bytes
            record_index += 1
        buckets[length] = bucket
    return data, word_count, counts, buckets


def build_index_bytes(lexd_path, block_records=64):
    if block_records not in (32, 64):
        raise ValueError("block_records must be 32 or 64")
    data, word_count, counts, buckets = read_lexd(lexd_path)

    descriptors = []
    payloads = []
    offset = HEADER_SIZE
    for length in range(MIN_LENGTH, MAX_LENGTH + 1):
        bucket = buckets[length]
        block_count = (len(bucket) + block_records - 1) // block_records
        bitmap_words = (block_count + 31) // 32
        descriptors.append((block_count, bitmap_words, offset))
        # Layout: [position][letter][32-bit bitmap word].
        values = [0] * (length * 26 * bitmap_words)
        for record_number, word in enumerate(bucket):
            block_number = record_number // block_records
            bitmap_word = block_number // 32
            bitmap_bit = 1 << (block_number & 31)
            for position, letter in enumerate(word):
                item = (position * 26 + (letter - 65)) * bitmap_words + bitmap_word
                values[item] |= bitmap_bit
        payload = b"".join(UINT32.pack(value) for value in values)
        payloads.append(payload)
        offset += len(payload)

    prefix = PREFIX.pack(
        INDEX_MAGIC, INDEX_VERSION, HEADER_SIZE, block_records,
        word_count, LEXD_RECORD_SIZE, binascii.crc32(data) & 0xFFFFFFFF)
    header = prefix + b"".join(DESCRIPTOR.pack(*item) for item in descriptors)
    if len(header) != HEADER_SIZE:
        raise AssertionError("Unexpected index header size")
    return header + b"".join(payloads)


def build(lexd_path, output_path, block_records=64):
    result = build_index_bytes(lexd_path, block_records)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(result)
    return {
        "output": str(destination),
        "block_records": block_records,
        "index_bytes": len(result),
        "header_bytes": HEADER_SIZE,
        "dictionary_crc32": "%08X" % (binascii.crc32(Path(lexd_path).read_bytes()) & 0xFFFFFFFF),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dictionary", type=Path, help="input LEXD v1 dictionary")
    parser.add_argument("output", type=Path, help="output companion .lexi file")
    parser.add_argument("--block-records", type=int, choices=(32, 64), default=64)
    args = parser.parse_args()
    for key, value in build(args.dictionary, args.output, args.block_records).items():
        print("%s: %s" % (key, value))


if __name__ == "__main__":
    main()
