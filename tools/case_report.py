"""Read a finished Tour, emit only aggregate measurements and a lift timing diagram."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def measure(tour):
    def load(name):
        return json.loads((tour / (name + ".json")).read_text(encoding="utf-8-sig"))
    route, clear, scene = map(load, ("schedule", "clear", "assembly"))
    if not clear["passed"] or not route["frames"] == clear["frames"] == scene["frames"]:
        raise ValueError("Geometry and schedule disagree")
    values = {key: route[key] for key in ("frames", "seconds", "metres", "steps",
                                         "maxspeed", "maxturn", "gates")}
    values.update(objects=scene["objects"], lights=scene["lights"],
                  segments=len(route["rooms"]), transitions=len(route["cuts"]) - 2,
                  min_margin_m=clear["min_margin_m"], door_open_fraction=clear["gate_min_open"],
                  triangles=sum(s["triangles"] for s in clear["stages"]))
    with (tour / "doors.csv").open("r", encoding="utf-8-sig", newline="") as f:
        doors = [list(map(int, row[3:7])) for row in csv.reader(f) if row[1] == "L12"]
    values["elevator"] = dict(entrance=doors[0], exit=doors[1],
                               travel=[n + 1 for n in route["lift"]],
                               handoff=route["cuts"][-2] + 1)
    for tag in ("main", "hd"):
        v = load(tag + "_audit")
        stream = v["video"]
        if not v["pts"] or int(stream["nb_frames"]) != v["frames"]:
            raise ValueError(f"{tag} count mismatch")
        values[tag] = dict(codec=stream["codec_name"], profile=stream["profile"],
                           width=stream["width"], height=stream["height"], fps=stream["avg_frame_rate"],
                           frames=v["frames"], chapters=v["chapters"], bytes=v["bytes"],
                           audio_hz=v["audio"]["rate"], audio_correlation=round(v["audio"]["corr"], 6),
                           realtime_decode=v["realtime"])
    return values


def diagram(report):
    e = report["elevator"]
    start, end = e["travel"]
    cut = e["handoff"]
    if not e["entrance"][-1] < start < cut < end < e["exit"][0]:
        raise ValueError("Lift is moving with a door open or handoff is outside the ride")
    def x(f):
        return round(174 + ((f-1)/120-212) * 57.75, 1)
    def stamp(f):
        return f"03:{(f-1)/120-180:05.2f}"
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 404" width="1160" height="404" role="img">',
             '<title>用两道关闭的电梯门衔接布景</title>',
             '<rect width="1160" height="404" fill="#102f2e" rx="12"/>',
             '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="#f8f5e9" font-size="18">']
    def text(a, b, s, size=18, color="#f7f4e9", anchor="start"):
        lines.append(f'<text x="{a}" y="{b}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{s}</text>')
    text(32, 43, "电梯里的四秒钟", 27)
    text(1120, 41, "L12    /    120 fps    ·    帧号从 1 开始", 16, "#bfd5c9", "end")
    for i in range(0, 17, 2):
        a = 174 + 57.75*i
        lines.append(f'<path d="M{a} 94V310" stroke="#305451"/>')
        text(a, 82, f"03:{32+i}", 16, "#bcd1c9", "middle")
    a, b = x(e["entrance"][-1]), x(e["exit"][0])
    lines.append(f'<rect x="{a}" y="94" width="{b-a:.1f}" height="216" fill="#214b46"/>')
    for key, y, label in (("entrance", 146,"入口门"), ("exit", 288,"出口门")):
        a,b,c,d=map(x,e[key])
        text(32,y-6,label,19)
        lines.append(f'<path d="M174 {y}H{a}L{b} {y-34}H{c}L{d} {y}H1098" fill="none" stroke="#b2d8c4" stroke-width="4"/>')
    text(32,213,"轿厢高度",19)
    lines.append(f'<path d="M174 238H{x(start)}C{x(start)+107} 238 {x(end)-107} 176 {x(end)} 176H1098" fill="none" stroke="#ffbd70" stroke-width="4"/>')
    text(191,221,"0 m",16,"#f9c889")
    text(1098,165,"+4.585 m",16,"#f9c889","end")
    lines.append(f'<path d="M{x(cut)} 96V315" stroke="#ffd18b" stroke-width="2" stroke-dasharray="6 5"/><circle cx="{x(cut)}" cy="207" r="6" fill="#ffd18b"/>')
    text(x(cut)+12,130,"换景",18,"#ffd18b")
    text(32,353,stamp(e["entrance"][-1])+"  入口门关严")
    text(571,353,stamp(cut)+f"  第 {cut:,} 帧切换布景",19,"#ffd18b","middle")
    text(1120,353,stamp(e["exit"][0])+"  出口门开始打开",18,"#f7f4e9","end")
    text(32,384,"曲线示意开度与高度。时刻来自门机事件表和升降轨迹。",15,"#a9c4ba")
    return "\n".join(lines+["</g></svg>",""])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--tour", type=Path, default=ROOT/"pipeline/Tour")
    stats = measure(cli.parse_args().tour)
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    (out/"case.json").write_text(json.dumps(stats, indent=2)+"\n", encoding="utf-8")
    (out/"lift.svg").write_text(diagram(stats), encoding="utf-8")
    print(out)
