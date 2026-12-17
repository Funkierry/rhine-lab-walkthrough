"""Export only frame numbers, chapter names and aggregate checks from a Court build."""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text("utf-8-sig"))


def tables(walk, check, fps):
    sections = walk["sections"]
    count = walk["frames"]
    starts = [start for _, start in sections] + [count + 1]
    if starts[0] != 1 or any(a >= b for a, b in zip(starts, starts[1:])):
        raise ValueError("Chapter boundaries are out of order")
    chapters = []
    for i, (title, frame) in enumerate(sections):
        minutes, seconds = divmod((frame - 1) / fps, 60)
        chapters.append([i + 1, title, frame, starts[i + 1] - 1, f"{int(minutes):02}:{seconds:06.3f}"])
    events = {(gate, centre): (opening, full, closing, shut)
              for gate, opening, full, centre, closing, shut in walk["events"]}
    passages = []
    for crossing in sorted(check["thresholds"], key=lambda row: row["centre"]):
        gate, centre = crossing["gate"], crossing["centre"]
        first, last = crossing["first"], crossing["last"]
        if not 0 < first <= centre <= last <= count:
            raise ValueError(f"Invalid crossing at frame {centre}")
        if crossing["moving"]:
            opening, full, closing, shut = events.pop((gate, centre))
            if not (0 < opening < full <= first <= last <= closing < shut <= count
                    and crossing["min_open"] == 1):
                raise ValueError(f"Door {gate} is not fully open")
            gate = "D" + gate
        else:
            opening = full = closing = shut = ""
        passages.append([gate, opening, full, first, centre, last, closing, shut])
    if events or len(walk["events"]) != sum(t["moving"] for t in check["thresholds"]):
        raise ValueError("Unmatched door event")
    return chapters, passages


def export(court, dest):
    refit = court / "Refit"
    walk, check, build, scene, sweep = [read(refit / (name + ".json")) for name in
                                      ("walk", "walk_check", "construction", "assembly", "sweep")]
    film, master = [read(refit / "check" / (name + "_audit.json")) for name in ("film", "master")]
    if not all(r["passed"] for r in (check, scene, film, master)) or sweep["doorways"] or sweep["shortcut"]:
        raise ValueError("Unresolved geometry or delivery checks")
    if len({build["motion"], scene["motion_sha256"], check["motion_sha256"]}) != 1:
        raise ValueError("Motion data changed between checks")
    fps, frames = scene["fps"], walk["frames"]
    chapters, passages = tables(walk, check, fps)
    streams, picture = film["streams"], film["picture"]
    if (picture["decoded_frames"] != frames or not streams["cfr_pts"]
            or len(streams["chapters"]) != len(chapters)):
        raise ValueError("Unexpected film timeline")
    for row, tag in zip(chapters, streams["chapters"]):
        if tag["tags"]["title"] != row[1] or round(float(tag["start_time"]) * fps) + 1 != row[2]:
            raise ValueError(f"Wrong chapter at frame {row[2]}")
    summary = {
        "seconds": frames / fps, "frames": frames, "fps": fps, "chapters": len(chapters),
        "horizontal_m": round(walk["distance"], 3), "lift_frames": walk["lift"],
        "lift_rise_m": check["lift_rise_m"], "meshes": build["meshes"], "lights": build["lights"],
        "relief_objects": scene["identity"]["objects"],
        "corridors": sum(k.startswith("H") for k in build["passages"]),
        "junctions": sum(k.startswith("J") for k in build["passages"]),
        "door_systems": len(scene["gates"]), "door_cycles": len(walk["events"]),
        "crossings": len(passages), "eye_margin_m": check["eye_margin_m"],
        "audio_hz": int(streams["audio_stream"]["sample_rate"]),
        "audio_channels": streams["audio_stream"]["channels"],
        "checks": {"decoded_4k": picture["decoded_frames"], "constant_pts": streams["cfr_pts"],
                   "jump_candidates": picture["jump_count"], "review_items": len(film["review"]) + len(master["review"])},
        "deliveries": [{k: item[k] for k in ("frames", "seconds", "fps", "chapters")}
                       for item in master["files"].values()],
    }
    mix = court / "audio/mix.json"
    if mix.is_file():
        audio = read(mix)
        if audio["inputs"]["Court/motion.npz"] != build["motion"]:
            raise ValueError("Mix does not match the camera path")
        summary["footfalls"] = audio["effects"]["contacts"]
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "refit.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", "utf-8")
    for name, header, rows in (
        ("chapters", ["章", "区域", "起始帧", "结束帧", "起始时间"], chapters),
        ("passages", ["门位", "开始开门", "完全开启", "进入门槛", "通过中线", "离开门槛", "开始关门", "完全关闭"], passages),
    ):
        with (dest / (name + ".csv")).open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
    print(f"{len(chapters)} chapters, {len(passages)} crossings → {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--court", type=Path, default=ROOT / "pipeline/Court")
    parser.add_argument("--out", type=Path, default=ROOT / "build/refit")
    args = parser.parse_args()
    export(args.court, args.out)
