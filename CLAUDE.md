# move-files

Watches a folder and automatically routes incoming files to destination folders based on their extension.

Works with any file source: Syncthing, LocalSend, or manual drops.

## Do you need this script?

| Goal | Solution |
|---|---|
| Sync files to **one folder** | Syncthing alone — point its local folder directly to your destination. No script needed. |
| **Auto-move by file type** into different folders | Syncthing + `move-files watch` |

## Routing rules

Edit `OUTPUT_FOLDERS` and `FALLBACK_FOLDER` at the top of `move-files.py` to change where file types go.
Both `sync` and `watch` use the same rules.

| Extension | Destination |
|---|---|
| `.jpg` `.jpeg` `.png` `.gif` `.heic` | `~/Pictures/phone` |
| `.mp4` `.mov` | `~/Movies/phone` |
| `.pdf` | `~/Documents/phone` |
| `.txt` | `~/notes_phone` |
| anything else | `~/Downloads/moved` (fallback) |

## Install

```bash
bash install.sh
```

Creates a `.venv`, installs `click`, and registers `move-files` as a terminal command via `~/.local/bin/move-files`. No `sudo` required.

## Usage

### Watch mode — auto-route files as they arrive

```bash
move-files watch
# Monitors ~/Downloads/phone, routes new files by extension automatically
# Press Ctrl+C to stop
```

```bash
move-files watch -i ~/Downloads/phone   # custom input folder
```

### Sync mode — one-shot route of everything in the folder

```bash
move-files sync
move-files sync -i ~/Downloads    # custom input folder
move-files sync --dry-run         # preview without touching files
move-files sync --overwrite       # overwrite existing files
```

### Other

```bash
move-files --help
```

## All options

Both `sync` and `watch` share the same flags (except `--dry-run`):

| Flag | Default | Description |
|---|---|---|
| `--input / -i` | `~/Downloads/phone` | Folder to scan / watch |
| `--overwrite` | off | Overwrite existing files in destination |
| `--dry-run` | off | Preview only, touch nothing (`sync` only) |

## Getting files from your phone

### Option A — Syncthing (recommended, fully automatic)

| Platform | Command |
|---|---|
| macOS | `brew install syncthing && brew services start syncthing` |
| Linux | `sudo apt install syncthing && syncthing &` |
| Windows | Download from [syncthing.net](https://syncthing.net/downloads/) and run |

1. Open `http://127.0.0.1:8384` and install Syncthing on Android (Play Store)
2. Link devices: **Actions → Show ID** → paste into Android Syncthing
3. Share a folder from Android → accept on your computer, set local path to `~/Downloads/phone`
4. Run `move-files watch -i ~/Downloads/phone`

Files sync automatically whenever both devices are on the same WiFi.
Can also run on a Raspberry Pi as an always-on sync hub (`sudo apt install syncthing`).

### Option B — LocalSend (manual send each time)

| Platform | Command |
|---|---|
| macOS | `brew install --cask localsend` |
| Linux | Download the `.AppImage` from [localsend.org](https://localsend.org) |
| Windows | `winget install localsend.localsend` |

Install LocalSend on Android (Play Store). Both devices must be on the same WiFi and have LocalSend open. Share any file → pick your computer → run `move-files sync`.

## Project structure

```
move-files/
├── move-files.py          # CLI source
├── requirements.txt       # click>=8.0
├── requirements-dev.txt   # pytest
├── install.sh             # macOS/Linux installer
├── install.ps1            # Windows installer
├── LICENSE                # MIT
├── tests/
│   └── test_dest.py       # extension routing tests
└── CLAUDE.md              # this file
```

## Dependencies

- Python 3.10+
- `click` — installed into `.venv` by `install.sh`
- All other libraries (`shutil`, `time`, `pathlib`) are Python stdlib

## Running tests

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```
