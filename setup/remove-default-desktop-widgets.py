"""Clear the known stock desktop widget set from Notification Center's plist."""

import plistlib
import subprocess
import sys
import tempfile
from pathlib import Path


DEFAULT_WIDGETS = {
    "com.apple.CalendarWidget.CalendarMonthWidget",
    "com.apple.weather.widget",
    "com.apple.Photos.PhotosReliveWidget",
}


def remove_stock_layout(preferences):
    # Desktop placements refer to the UUIDs of records in the shared instance list.
    widgets = preferences["widgets"]
    layout = plistlib.loads(widgets["DesktopWidgetPlacementStorage"])
    resolutions = [
        resolution
        for display in layout["NumberedDisplays"]
        for resolution in display["Resolutions"]
    ]
    desktop_ids = {
        item["Identifier"].lower()
        for resolution in resolutions
        for group in resolution["Groups"]
        for item in group["Items"]
    }
    if len(desktop_ids) != len(DEFAULT_WIDGETS):
        return False

    matched_ids = set()
    matched_widgets = set()
    retained = []
    for blob in widgets["instances"]:
        instance = plistlib.loads(blob)
        identifier = instance["uuid"].lower()
        if identifier not in desktop_ids:
            retained.append(blob)
            continue
        archive = plistlib.loads(instance["widget"])
        names = DEFAULT_WIDGETS.intersection(
            obj for obj in archive["$objects"] if isinstance(obj, str)
        )
        if identifier in matched_ids or len(names) != 1:
            return False
        matched_ids.add(identifier)
        matched_widgets.update(names)

    if matched_ids != desktop_ids or matched_widgets != DEFAULT_WIDGETS:
        return False

    for resolution in resolutions:
        resolution["Groups"].clear()
    widgets["instances"] = retained
    widgets["DesktopWidgetPlacementStorage"] = plistlib.dumps(
        layout, fmt=plistlib.FMT_BINARY
    )
    return True


def main():
    path = Path.home() / (
        "Library/Containers/com.apple.notificationcenterui/Data/Library/"
        "Preferences/com.apple.notificationcenterui.plist"
    )
    try:
        original = path.read_bytes()
    except FileNotFoundError:
        return

    preferences = plistlib.loads(original)
    try:
        changed = remove_stock_layout(preferences)
    except (KeyError, TypeError, AttributeError, ValueError, plistlib.InvalidFileException):
        print("Skipped desktop widget removal because the saved format was unrecognized.")
        return
    if not changed:
        return

    with tempfile.NamedTemporaryFile(prefix="desktop-widgets-edited-", suffix=".plist") as edited:
        plistlib.dump(preferences, edited, fmt=plistlib.FMT_BINARY)
        edited.flush()
        if path.read_bytes() != original:
            print("Skipped desktop widget removal because preferences changed during setup.")
            return
        with tempfile.NamedTemporaryFile(
            prefix="desktop-widgets-backup-", suffix=".plist", delete=False
        ) as backup:
            backup.write(original)
        print(f"Widget preferences backed up to {backup.name}", flush=True)
        subprocess.run(
            ["/usr/bin/defaults", "import", str(path.with_suffix("")), edited.name],
            check=True,
        )
    # A logout also reloads the layout if Notification Center is already stopped.
    subprocess.run(
        ["/usr/bin/killall", "NotificationCenter"],
        stderr=subprocess.DEVNULL,
        check=False,
    )
    print("Removed the preinstalled desktop widgets.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, plistlib.InvalidFileException, subprocess.CalledProcessError) as error:
        sys.exit(f"Desktop widget cleanup failed: {error}")
