
import shutil
import sys
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]

DRIVE = Path("/content/drive/MyDrive")

BACKUP = DRIVE / "TicketRouter_Practice_Backups"

FILES = [
    "mlflow.db",
    "mlruns",
    "mlartifacts",
    ".dvc/cache",
    "models"
]

def copy_item(source, destination):
    destination.parent.mkdir(
        parents=True, exist_ok=True
    )

    if source.is_dir():
        shutil.copytree(source, destination)
    else:
        shutil.copy2(source, destination)


def save():
    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    folder = BACKUP / timestamp
    folder.mkdir(parents=True)

    for item in FILES:
        source = ROOT / item

        if source.exists():
            copy_item(source, folder / item)
            print("Saved:", item)

    (folder / "complete.txt").touch()
    print("Backup completed")


def restore():
    backups = sorted(
        p.parent for p in BACKUP.glob("*/complete.txt")
    )

    if not backups:
        print("No previous backup found")
        return

    latest = backups[-1]

    for item in FILES:
        source = latest / item
        destination = ROOT / item

        if source.exists() and not destination.exists():
            copy_item(source, destination)
            print("Restored:", item)

    print("Restore completed")


if __name__ == "__main__":

    if not DRIVE.is_dir():
        raise RuntimeError("Mount Google Drive first")

    if len(sys.argv) != 2:
        print("Choose save or restore")

    elif sys.argv[1] == "save":
        save()

    elif sys.argv[1] == "restore":
        restore()

    else:
        print("Invalid command")
