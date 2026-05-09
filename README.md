# move-files

A small macOS CLI that can watch a folder and automatically moves incoming files to destination folders based on their extension.

Useful with **[Syncthing](https://github.com/syncthing/syncthing)** or **[LocalSend](https://github.com/localsend/localsend)** to auto-move files received from your phone.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/jensrot/move-files/main/install.sh | bash
```

Requires Python 3.10+ and installs into `~/.local/share/move-files/` with its own virtual environment. No `sudo` needed.

If `move-files` is not found after install, add this to your `~/.zshrc`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

## Usage

```bash
move-files                  # interactive menu
move-files --dry-run        # preview what would be moved
move-files watch            # auto-move files as they arrive
move-files return           # move files back to the input folder
```

## Routing rules

Edit `INPUT_FOLDER` `OUTPUT_FOLDERS` and `FALLBACK` at the top of `move-files.py` to change where file types go:

```python
INPUT_FOLDER = "~/Downloads/phone"

OUTPUT_FOLDERS = {
    ".jpg":  "~/Pictures/phone",
    ".jpeg": "~/Pictures/phone",
    ".png":  "~/Pictures/phone",
    ".gif":  "~/Pictures/phone",
    ".heic": "~/Pictures/phone",
    ".mp4":  "~/Movies/phone",
    ".mov":  "~/Movies/phone",
    ".pdf":  "~/Documents/phone",
    ".txt":  "~/notes_phone",
}

FALLBACK_FOLDER = "~/Downloads/moved"
```

## Getting files from your phone

### [Syncthing](https://github.com/syncthing/syncthing) (recommended — fully automatic)

1. `brew install syncthing && brew services start syncthing`
2. Open `http://127.0.0.1:8384` and install Syncthing on Android (Play Store)
3. Link devices and share a folder from Android to `~/Downloads/phone` on macOS
4. Run `move-files watch -i ~/Downloads/phone`

Files sync automatically over WiFi — no manual steps after setup. Also works on a Raspberry Pi (`sudo apt install syncthing`).

### [LocalSend](https://github.com/localsend/localsend) (manual send each time)

1. `brew install --cask localsend` + install on Android (Play Store)
2. Both devices on the same WiFi, both apps open
3. Share any file → LocalSend → pick your Mac
4. Run `move-files` to move what arrived

## Development

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

## Requirements

- macOS
- Python 3.10+
- `click` (installed automatically)
