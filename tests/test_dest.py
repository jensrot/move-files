import importlib.util
import pytest
from pathlib import Path

# move-files.py can't be imported normally because of the hyphen in the filename,
# so we load it by file path instead.
_spec = importlib.util.spec_from_file_location("move_files", Path(__file__).parent.parent / "move-files.py")
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

# Pull out only what we need from the loaded module.
_dest = _mod._dest
OUTPUT_FOLDERS = _mod.OUTPUT_FOLDERS
FALLBACK_FOLDER = _mod.FALLBACK_FOLDER


@pytest.mark.parametrize("ext,expected", [
    # Every extension in OUTPUT_FOLDERS gets a test case automatically.
    # Adding a new extension to OUTPUT_FOLDERS will include it here with no extra test code.
    *[(ext, folder) for ext, folder in OUTPUT_FOLDERS.items()],

    # Unknown extensions should fall back to FALLBACK_FOLDER.
    (".xyz", FALLBACK_FOLDER),

    # Extensions are lowercased before lookup, so .JPG should match .jpg.
    (".JPG", OUTPUT_FOLDERS[".jpg"]),

    # Files with no extension should fall back to FALLBACK_FOLDER.
    ("", FALLBACK_FOLDER),
])
def test_dest(ext, expected, tmp_path):
    # Create a real (empty) file so Path.suffix works correctly.
    f = tmp_path / f"file{ext}"
    f.touch()
    assert _dest(f) == Path(expected).expanduser()
