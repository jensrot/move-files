#!/usr/bin/env python3
"""move-files: Route incoming files by extension. Edit INPUT_FOLDER, OUTPUT_FOLDERS and FALLBACK_FOLDER below."""

import click
import shutil
import time
from pathlib import Path

# Default folder to scan or watch.
INPUT_FOLDER = "~/Downloads/phone"

# Maps file extensions to destination folders.
# Add or change entries here to route new file types.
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

# Any extension not listed in OUTPUT_FOLDERS lands here.
# Can also be the same as the input folder.
FALLBACK_FOLDER = "~/Downloads/moved"


def _dest(f):
    # Look up the destination by extension (case-insensitive), fall back if unknown.
    return Path(OUTPUT_FOLDERS.get(f.suffix.lower(), FALLBACK_FOLDER)).expanduser()


def _transfer(src, overwrite, quiet=False):
    dest = _dest(src)
    dst = dest / src.name

    # Skip if the file already exists at the destination, unless overwrite is on.
    if dst.exists() and not overwrite:
        if not quiet:
            click.echo(f"  Skip : {src.name} (exists, use --overwrite)")
        return None

    dest.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), dst)
    if not quiet:
        click.echo(f"  Moved : {src.name}  →  {dest}")
    return dest


def _run_move(input_folder, overwrite, dry_run):
    in_dir = Path(input_folder).expanduser()
    if not in_dir.exists():
        raise click.ClickException(f"Folder not found: {in_dir}")

    # Exclude hidden files and symlinks; include both files and directories (e.g. .app bundles).
    files = [f for f in sorted(in_dir.iterdir()) if not f.is_symlink() and not f.name.startswith(".")]
    if not files:
        click.echo(f"No files found in {in_dir}")
        return

    click.echo(f"Input  : {in_dir}  ({len(files)} file(s))\n")

    transferred = skipped = 0
    for f in files:
        if dry_run:
            dest = _dest(f)
            status = "would skip" if (dest / f.name).exists() and not overwrite else "would move"
            click.echo(f"  {status} : {f.name}  →  {dest}")
        elif _transfer(f, overwrite):
            transferred += 1
        else:
            skipped += 1

    if not dry_run:
        click.echo(f"\nDone — {transferred} moved, {skipped} skipped.")


# invoke_without_command=True means running `move-files` with no subcommand
# shows the interactive menu instead of the help text.
@click.group(name="move-files", invoke_without_command=True)
@click.version_option("1.0.0")
@click.pass_context
@click.option("--input", "-i", "input_folder", default=INPUT_FOLDER, show_default=True, help="Folder to scan")
@click.option("--overwrite", is_flag=True, help="Overwrite existing files in destination")
@click.option("--dry-run", is_flag=True, help="Preview without touching any files")
def cli(ctx, input_folder, overwrite, dry_run):
    """Move incoming files to folders based on their extension."""
    if ctx.invoked_subcommand is not None:
        return

    # If any option was explicitly passed, skip the menu and run move directly.
    if dry_run or overwrite or input_folder != INPUT_FOLDER:
        _run_move(input_folder, overwrite, dry_run)
        return

    click.echo("What do you want to do?\n")
    click.echo("  1) Move now")
    click.echo("  2) Preview (dry-run)")
    click.echo("  3) Watch folder")
    click.echo("  4) Return files\n")

    choice = click.prompt("Choice", type=click.Choice(["1", "2", "3", "4"]), default="1", show_default=True)

    if choice == "1":
        if click.confirm("Are you sure?", default=False):
            _run_move(input_folder, overwrite, dry_run=False)
    elif choice == "2":
        _run_move(input_folder, overwrite, dry_run=True)
    elif choice == "3":
        ctx.invoke(watch, input_folder=input_folder, overwrite=overwrite)
    elif choice == "4":
        if click.confirm("Are you sure?", default=False):
            ctx.invoke(restore, input_folder=input_folder, dry_run=False)


@cli.command()
@click.option("--input", "-i", "input_folder", default=INPUT_FOLDER, show_default=True, help="Folder to scan")
@click.option("--overwrite", is_flag=True, help="Overwrite existing files in destination")
@click.option("--dry-run", is_flag=True, help="Preview without touching any files")
def sync(input_folder, overwrite, dry_run):
    """Move all files in the input folder by extension."""
    _run_move(input_folder, overwrite, dry_run)


@cli.command()
@click.option("--input", "-i", "input_folder", default=INPUT_FOLDER, show_default=True, help="Folder to watch")
@click.option("--overwrite", is_flag=True, help="Overwrite existing files in destination")
def watch(input_folder, overwrite):
    """Watch a folder and move new files by extension as they arrive. Press Ctrl+C to stop."""
    in_dir = Path(input_folder).expanduser()
    if not in_dir.exists():
        raise click.ClickException(f"Folder not found: {in_dir}")

    click.echo(f"Watching : {in_dir}")
    click.echo("Routing  :")
    for ext, dest in OUTPUT_FOLDERS.items():
        click.echo(f"  {ext:<8} → {dest}")
    click.echo(f"  (other)  → {FALLBACK_FOLDER}\n\nPress Ctrl+C to stop.\n")

    # Snapshot of files already in the folder so we don't move pre-existing files on startup.
    seen = {f.name for f in in_dir.iterdir() if not f.is_symlink() and not f.name.startswith(".")}

    try:
        while True:
            for f in in_dir.iterdir():
                if not f.is_symlink() and not f.name.startswith(".") and f.name not in seen:
                    seen.add(f.name)
                    click.echo(f"New file : {f.name}")
                    try:
                        dest = _transfer(f, overwrite, quiet=True)
                        click.echo(f"  → Moved to {dest}" if dest else "  → Skipped (exists)")
                    except Exception as exc:
                        click.echo(f"  → Error: {exc}")
            time.sleep(3)
    except KeyboardInterrupt:
        click.echo("\nStopped.")


# The CLI command is named "return" (a Python keyword), so we use name= and a different function name.
@cli.command(name="return")
@click.option("--input", "-i", "input_folder", default=INPUT_FOLDER, show_default=True, help="Folder to return files to")
@click.option("--dry-run", is_flag=True, help="Preview without touching any files")
def restore(input_folder, dry_run):
    """Move files from all destination folders back to the input folder."""
    in_dir = Path(input_folder).expanduser()
    if not in_dir.exists():
        raise click.ClickException(f"Folder not found: {in_dir} — create it first.")

    # Collect every unique destination folder, including the fallback.
    destinations = {Path(d).expanduser() for d in set(OUTPUT_FOLDERS.values()) | {FALLBACK_FOLDER}}

    moved = 0
    for dest in destinations:
        if not dest.exists():
            continue
        for f in sorted(dest.iterdir()):
            if not f.is_file() or f.name.startswith("."):
                continue
            if dry_run:
                click.echo(f"  would return : {f.name}  ←  {dest}")
            else:
                shutil.move(str(f), in_dir / f.name)
                click.echo(f"  Returned : {f.name}  ←  {dest}")
                moved += 1

    if not dry_run:
        click.echo(f"\nDone — {moved} returned.")


if __name__ == "__main__":
    cli()
