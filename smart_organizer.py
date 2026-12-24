
import argparse
import hashlib
import json
import shutil
import time

from datetime import datetime
from pathlib import Path


class SmartFolderOrganizer:
    """
    Organize files automatically, detect exact duplicates,
    monitor folders and restore previous file operations.
    """

    CATEGORIES = {
        "Images": {
            ".jpg", ".jpeg", ".png", ".gif",
            ".bmp", ".webp", ".svg"
        },
        "Documents": {
            ".pdf", ".doc", ".docx", ".txt",
            ".ppt", ".pptx"
        },
        "Data_Sheets": {
            ".csv", ".xlsx", ".xls", ".json", ".xml"
        },
        "Code": {
            ".py", ".java", ".cpp", ".c",
            ".js", ".html", ".css"
        },
        "Archives": {
            ".zip", ".rar", ".7z", ".tar", ".gz"
        },
        "Installers": {
            ".exe", ".msi", ".apk", ".dmg"
        },
        "Media": {
            ".mp3", ".mp4", ".wav", ".avi",
            ".mkv", ".mov"
        },
        "Others": set()
    }

    INCOMPLETE_EXTENSIONS = {
        ".crdownload", ".part", ".tmp"
    }

    def __init__(self, source: Path, dry_run: bool = False):
        """Initialize the organizer and its configuration."""

        self.source = source.resolve()
        self.dry_run = dry_run

        self.log_file = self.source / "organizer.log"
        self.history_file = self.source / "organizer_history.json"

        self.duplicates_dir = self.source / "Duplicates"

        # Stores hash -> original file path.
        self.hash_index: dict[str, Path] = {}

        # Stores all successful moves in this session.
        self.session_actions: list[dict[str, str]] = []

        # Files that should never be processed as input.
        self.internal_files = {
            self.log_file,
            self.history_file
        }

    def log(self, message: str):
        """Print and save timestamped activity messages."""

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        message = f"[{timestamp}] {message}"

        print(message)

        if not self.dry_run:
            with self.log_file.open("a", encoding="utf-8") as file:
                file.write(message + "\n")

    def get_category(self, file: Path) -> str:
        """Identify a file category using its extension."""

        extension = file.suffix.lower()

        for category, extensions in self.CATEGORIES.items():
            if extension in extensions:
                return category

        return "Others"

    def is_incomplete(self, file: Path) -> bool:
        """Identify temporary or incomplete download files."""

        return file.suffix.lower() in self.INCOMPLETE_EXTENSIONS

    def calculate_hash(self, file: Path) -> str:
        """Calculate the SHA-256 hash of a file in chunks."""

        sha256 = hashlib.sha256()

        with file.open("rb") as source_file:
            for chunk in iter(
                lambda: source_file.read(65536), b""
            ):
                sha256.update(chunk)

        return sha256.hexdigest()

    def unique_path(self, destination: Path) -> Path:
        """Generate a filename that does not already exist."""

        if not destination.exists():
            return destination

        counter = 1

        while True:
            candidate = (
                destination.parent /
                f"{destination.stem}_{counter}{destination.suffix}"
            )

            if not candidate.exists():
                return candidate

            counter += 1

    def save_history(self):
        """Persist all successful moves in the current session."""

        if self.dry_run or not self.session_actions:
            return

        history = {
            "timestamp": datetime.now().isoformat(),
            "actions": self.session_actions
        }

        with self.history_file.open("w", encoding="utf-8") as file:
            json.dump(history, file, indent=4)

    def move_file(self, file: Path, destination: Path):
        """Move a file safely and record its original location."""

        if self.dry_run:
            destination = self.unique_path(destination)

            self.log(
                f"[DRY RUN] {file.name} -> {destination}"
            )
            return

        try:
            destination.parent.mkdir(
                parents=True, exist_ok=True
            )

            destination = self.unique_path(destination)

            # Move without intentionally replacing existing files.
            shutil.move(str(file), str(destination))

            action = {
                "source": str(file),
                "destination": str(destination)
            }

            self.session_actions.append(action)

            # Save immediately so a watch-mode interruption
            # does not lose the recorded operations.
            try:
                self.save_history()
            except OSError as error:
                self.log(f"WARNING: History save failed: {error}")

            self.log(
                f"MOVED: {file.name} -> {destination}"
            )

        except OSError as error:
            self.log(f"ERROR moving {file.name}: {error}")

    def build_hash_index(self):
        """
        Index existing organized files to detect duplicates
        across previous and current cleanup sessions.
        """

        for category in self.CATEGORIES:
            folder = self.source / category

            if not folder.exists():
                continue

            for file in folder.iterdir():

                if not file.is_file():
                    continue

                if self.is_incomplete(file):
                    continue

                try:
                    file_hash = self.calculate_hash(file)

                    self.hash_index.setdefault(
                        file_hash, file
                    )

                except OSError as error:
                    self.log(
                        f"ERROR hashing {file.name}: {error}"
                    )

    def process_file(self, file: Path):
        """Check a file for duplicates and organize it."""

        if not file.is_file():
            return

        if self.is_incomplete(file):
            return

        try:
            file_hash = self.calculate_hash(file)

        except OSError as error:
            self.log(
                f"ERROR reading {file.name}: {error}"
            )
            return

        # Check whether identical content already exists.
        if file_hash in self.hash_index:

            original = self.hash_index[file_hash]

            self.log(
                f"DUPLICATE FOUND: {file.name} "
                f"(matches {original.name})"
            )

            destination = self.duplicates_dir / file.name

            self.move_file(file, destination)

        else:
            # Register the file before moving it.
            self.hash_index[file_hash] = file

            category = self.get_category(file)

            destination = (
                self.source / category / file.name
            )

            self.move_file(file, destination)

    def get_input_files(self) -> list[Path]:
        """Return eligible files directly inside the source folder."""

        return [
            file for file in self.source.iterdir()
            if file.is_file()
            and file not in self.internal_files
            and not self.is_incomplete(file)
        ]

    def organize_once(self):
        """Perform a single organization pass."""

        self.build_hash_index()

        files = self.get_input_files()

        self.log(
            f"Starting cleanup. Files found: {len(files)}"
        )

        for file in files:
            self.process_file(file)

        self.log("Cleanup completed.")

    def wait_until_stable(self, file: Path) -> bool:
        """
        Wait for a file's size and modification time to stabilize.
        Helps avoid processing files during active downloads.
        """

        try:
            first = file.stat()

            time.sleep(1)

            second = file.stat()

            return (
                first.st_size == second.st_size
                and first.st_mtime_ns == second.st_mtime_ns
            )

        except OSError:
            return False

    def watch_folder(self):
        """Continuously monitor the source folder for new files."""

        self.build_hash_index()

        self.log(
            "Watch mode started. Press Ctrl+C to stop."
        )

        # Prevent repeated dry-run previews of unchanged files.
        previewed: set[tuple[str, int, int]] = set()

        try:
            while True:

                files = self.get_input_files()

                for file in files:

                    if not self.wait_until_stable(file):
                        continue

                    if self.dry_run:
                        try:
                            stats = file.stat()

                            signature = (
                                str(file),
                                stats.st_size,
                                stats.st_mtime_ns
                            )

                            if signature in previewed:
                                continue

                            previewed.add(signature)

                        except OSError:
                            continue

                    self.process_file(file)

                time.sleep(2)

        except KeyboardInterrupt:
            self.log("Watch mode stopped.")

    def undo_last_session(self):
        """Restore files moved during the last recorded session."""

        if not self.history_file.exists():
            self.log("No history found. Nothing to undo.")
            return

        try:
            with self.history_file.open(
                "r", encoding="utf-8"
            ) as file:
                history = json.load(file)

        except (OSError, json.JSONDecodeError) as error:
            self.log(f"ERROR reading history: {error}")
            return

        actions = history.get("actions", [])

        if not actions:
            self.log("No recorded actions to undo.")
            return

        self.log(
            f"Starting undo. Recorded actions: {len(actions)}"
        )

        remaining_actions = []
        restored = 0

        # Reverse order ensures the latest movements are
        # restored before earlier movements.
        for action in reversed(actions):

            original = Path(action["source"])
            moved = Path(action["destination"])

            if not moved.exists():
                self.log(f"SKIPPED: Missing file {moved}")
                remaining_actions.append(action)
                continue

            if original.exists():
                self.log(
                    f"SKIPPED: Original path already exists: "
                    f"{original}"
                )
                remaining_actions.append(action)
                continue

            if self.dry_run:
                self.log(
                    f"[DRY RUN] RESTORE: {moved} -> {original}"
                )
                restored += 1
                continue

            try:
                original.parent.mkdir(
                    parents=True, exist_ok=True
                )

                safe_original = self.unique_path(original)

                shutil.move(
                    str(moved), str(safe_original)
                )

                restored += 1

                self.log(
                    f"RESTORED: {moved.name} -> {safe_original}"
                )

            except OSError as error:
                self.log(
                    f"ERROR restoring {moved.name}: {error}"
                )
                remaining_actions.append(action)

        if not self.dry_run:

            # Keep only failed or skipped operations.
            history["actions"] = list(
                reversed(remaining_actions)
            )

            history["undone_at"] = datetime.now().isoformat()

            try:
                with self.history_file.open(
                    "w", encoding="utf-8"
                ) as file:
                    json.dump(history, file, indent=4)

            except OSError as error:
                self.log(f"ERROR updating history: {error}")

        self.log(
            f"Undo completed. Files restored: {restored}"
        )


def main():
    """Parse CLI arguments and start the organizer."""

    parser = argparse.ArgumentParser(
        description=(
            "Smart Folder Organizer & Duplicate File Guard"
        )
    )

    parser.add_argument(
        "--folder",
        type=Path,
        default=Path("demo_files"),
        help="Folder to organize"
    )

    parser.add_argument(
        "--mode",
        choices=["once", "watch", "undo"],
        default="once",
        help="Execution mode"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview operations without moving files"
    )

    args = parser.parse_args()

    if not args.folder.exists() or not args.folder.is_dir():
        parser.error(
            f"Invalid folder: {args.folder}"
        )

    organizer = SmartFolderOrganizer(
        source=args.folder,
        dry_run=args.dry_run
    )

    if args.mode == "once":
        organizer.organize_once()

    elif args.mode == "watch":
        organizer.watch_folder()

    elif args.mode == "undo":
        organizer.undo_last_session()


if __name__ == "__main__":
    main()
