# LexEpoc

**Wordgame for Psion — Version 1.0**

LexEpoc is a word game for EPOC Release 5, designed for the Psion Series 5, 5mx and Series 7.

## Supported devices

- Psion Series 5 and 5mx
- Psion Series 7

## Installation

The distribution archive contains:

- `LEXEPOC.SIS` — application installer
- `LEXEPOC.DIC` — dictionary required to look-up word definitions (optional, but recommended)
- `README.TXT` — device-specific installation instructions

Extract the archive before installing. The SIS installer is required; the dictionary is optional but recommended.

### Series 5 and 5mx

1. Insert a CompactFlash card with sufficient free space.
2. Transfer `LEXEPOC.SIS` and, if desired, `LEXEPOC.DIC` to the Psion.
3. Open the SIS file and install LexEpoc on drive `D:`.
4. If installing the dictionary, copy it to `D:\System\Apps\LexEpoc\LEXEPOC.DIC`.
5. Start LexEpoc from the Extras bar.

### Series 7

1. Insert a CompactFlash card with sufficient free space.
2. Transfer `LEXEPOC.SIS` and, if desired, `LEXEPOC.DIC` to the Psion.
3. Open the SIS file and install LexEpoc on drive `C:`.
4. If installing the dictionary, create `D:\System\Apps\LexEpoc\` on the CompactFlash card and copy `LEXEPOC.DIC` to the folder. This will take a while to copy over, so please be patient.
5. Start LexEpoc from the Extras bar.

**Important:** If installed, the dictionary must be on drive `D:`, regardless of where the application is installed. Create the folder if necessary and keep the card inserted while using the dictionary.

## Dictionary builder tools

The repository includes [Python dictionary builder scripts and instructions](tools/dictionary-builder/README.md) for creating custom playable-word dictionaries and 64-record production search indexes from ASCII word lists. These do not create the separate Word Explorer definition database or provide native support for additional alphabets.

## Screenshots

### Psion Series 7 – Gameplay

The main game board, player tile racks, scores, timers and game controls.

![LexEpoc gameplay on the Psion Series 7](screenshots/series-7-gameplay.jpg)

### Psion Series 5mx – Gameplay and hints

The compact Series 5mx layout, showing the game board, player information, tile rack and hint display.

![LexEpoc gameplay on the Psion Series 5mx](screenshots/series-5mx-gameplay.jpg)

### Psion Series 7 – Move history

Review previous moves, including individual words and their scores.

![LexEpoc move history on the Psion Series 7](screenshots/series-7-move-history.jpg)

## Project status

Version 1.0 is in preparation. This repository is intended for distribution packages and release information, rather than development source code.

## Author

LexEpoc Project by Shredder61.

© 2026 LexEpoc Project by Shredder61.
