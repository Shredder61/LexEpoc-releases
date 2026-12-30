# LexEpoc dictionary builder

These Python scripts create the binary playable-word dictionary (LEXD) and its positional bitmap search index (LEXI). They are copied from the LexEpoc development repository, branch `feature/workstream-2-ai-planning`. They do **not** create the separate Word Explorer definition database (`LEXEPOC.DIC`).

## Requirements

- Python 3.8 or later (3.8 is a recommended minimum, not a tested minimum).
- No third-party Python packages.

## Input word list

Create a plain ASCII text file, one word per line. Lines starting with `#` are comments. Example `words.txt`:

```text
# Example only, not a validated playable word list
CAT
CATS
DOG
DOGS
```

Use an authoritative word list whose licence permits redistribution and game use. The builder removes duplicates, converts ASCII words to uppercase, sorts by length and alphabetically, and skips blank lines and words outside 2–15 ASCII letters. Non-ASCII input (such as Portuguese accented letters) will fail the ASCII decoder; prepare an explicitly approved ASCII word list first. Removing accents may introduce ambiguity and does not provide a native Portuguese tile set.

## Build

From the repository root, on Windows:

```powershell
py tools/dictionary-builder/build_epoc_dictionary.py words.txt output/english.lexd
py tools/dictionary-builder/build_epoc_bitmap_index.py output/english.lexd output/english.lexi --block-records 64
```

On macOS or Linux use `python3` in place of `py`.

The first script prints the input and output SHA-256 hashes, word count, counts by length, and file size. The second validates the LEXD structure and prints the index size and LEXD CRC32. Rebuild the index whenever the LEXD changes. Keep the matching LEXD and LEXI together; do not mix files from different builds. The current LexEpoc production configuration uses 64 records per block; 32 is supported by the script for experimentation but is not required for release dictionaries.

To inspect the command options:

```powershell
py tools/dictionary-builder/build_epoc_dictionary.py --help
py tools/dictionary-builder/build_epoc_bitmap_index.py --help
```

## File formats

LEXD version 1: 68-byte header, followed by 16-byte records (one length byte and 15 zero-padded ASCII bytes). Words are grouped by length 2–15 and strictly alphabetical within each group.

LEXI version 1: 192-byte header with a descriptor for each length, followed by little-endian 32-bit positional bitmaps. The header records the matching LEXD CRC32, record size, word count and block size.

## LEXEPOC.DIC — Word Explorer definitions

`LEXEPOC.DIC` is a separate, optional definition database used by LexEpoc's Word Explorer. It is not the playable-word dictionary and is not required by these Python scripts.

| File | Purpose |
| --- | --- |
| `.LEXD` | Playable words used for word validation and search. |
| `.LEXI` | Bitmap index that accelerates searches against the matching LEXD file. |
| `.DIC` | Word definitions used by Word Explorer. |

The release installation location for the definition database is:

```text
D:\System\Apps\LexEpoc\LEXEPOC.DIC
```

The DIC file must be on the CompactFlash card (drive D:), even if the application itself is installed on another drive.

**Binary format status:** The internal DIC header, record layout, encoding and lookup/indexing scheme have not been verified from the source code or a binary sample. Do not assume that it is plain text, CSV, or compatible with the LEXD or LEXI formats. The builders in this directory cannot create or convert DIC files.

A future DIC builder would first require inspection of the existing reader and database, plus a suitably licensed word-and-definition source. Until then, use the definition database supplied with the official release.

## Installation and limitations

These tools only produce the word data and search indexes. The release SIS normally supplies its own playable dictionary data. The production index filename is `english.lexi`; use the exact matching LEXD and follow the application version's packaging and installation requirements before deployment. This repository does not yet provide a verified procedure for replacing the installed playable dictionary with custom files.

The separate `LEXEPOC.DIC` on CompactFlash supplies Word Explorer definitions. These scripts do not build it. Custom-language gameplay also requires compatible tiles, scoring, encoding and application support; a word list alone does not provide those changes.
