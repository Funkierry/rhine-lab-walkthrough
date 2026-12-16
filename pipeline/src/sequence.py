"""Inspect the production schedule without opening Blender or loading frames."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[1] / "Tour" / "schedule.json"


def validate(schedule: dict) -> list[str]:
    """Return one line per segment, checking both native and Blender frame numbers."""
    cuts, rooms = schedule["cuts"], schedule["rooms"]
    frames, seconds = schedule["frames"], schedule["seconds"]
    if not rooms or len(cuts) != len(rooms) + 1 or cuts[0] != 0 or cuts[-1] != frames:
        raise ValueError("The cut list must cover the complete timeline.")
    if seconds <= 0 or frames != seconds * 120:
        raise ValueError("Expected 120 frames per second.")
    rows = []
    for i, room in enumerate(rooms):
        a, b = cuts[i], cuts[i + 1]
        if a >= b or a % 4 or b % 4 or (room["a"], room["b"]) != (a + 1, b):
            raise ValueError(f"Bad stage boundary or 30 fps alignment at S{i+1:02d}.")
        t = room["room_start"]
        if not a <= round(t * 120) < b:
            raise ValueError(f"Entry cue outside S{i+1:02d}.")
        rows.append(
            f'S{i+1:02d}   {a + 1:05d}–{b:05d}   {a/120:7.3f}s   '
            f'{t:7.3f}s   {room["metres"]:6.2f}m   {room["name"]}'
        )
    if abs(sum(r["metres"] for r in rooms) - schedule["metres"]) > .0005 * (len(rooms)+1):
        raise ValueError("Segment distances disagree with the total.")
    return rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("schedule", nargs="?", type=Path, default=DEFAULT)
    path = cli.parse_args().schedule
    if not path.is_file():
        cli.error("Schedule missing. Run python pipeline/Tour/src/motion.py first.")
    schedule = json.loads(path.read_text(encoding="utf-8-sig"))
    rows = validate(schedule)
    print("段号  帧号（首尾含） 换景时刻    进场时刻     里程    位置")
    print(*rows, sep="\n")
    print(f'{schedule["frames"]} frames / {schedule["seconds"]} s / {schedule["metres"]} m')


if __name__ == "__main__":
    main()
