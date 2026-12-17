"""Generate the ten matched comparison pairs from two local, time-aligned films."""
import argparse
import json
import os
from pathlib import Path
import subprocess

cases=[
 (1055,'入口前室','从夜景进入树庭前，黄铜窗框与拱撑把光分成斜向的几段。地貌浮雕与墙裙共用同一条水平线。'),
 (4101,'前厅通廊','左侧的天体仪有独立的金属轨道与透光轴心。留意右侧灯下的明暗过渡与座椅下的接触阴影。'),
 (9389,'木饰面廊','书脊、架上小展品、皮革坐垫和木格栅，为通往理事厅的这段路保留了温暖色调。'),
 (11865,'控制室气闸','玻璃后方是成排的设备立管。门楣编号、灯带和护墙板上的检修分缝在同一套尺度下收口。'),
 (15477,'研究翼转角','细看仪表刻度、机柜压条、顶面的同心格栅，以及地面引导线在拐角处的反光。'),
 (19037,'南向温室','窗外加深了叶丛和遮阳百叶。扶手、窗棂和顶部的支撑把长廊分成一系列明暗不同的开间。'),
 (19549,'温室长廊中段','经过长椅时，阳光穿过窗框落到石材地面。对侧的瓷釉浮雕在侧光下显出厚度。'),
 (20507,'生态馆前室','门前的两排休息位以木饰面包边。珐琅绿壁板和暖色画灯把人引向生态馆入口。'),
 (24601,'前厅岔口','弧形嵌条把水平过道和转角连起来。顶灯加入同心环、放射状肋片和有厚度的边框。'),
 (25135,'回程电梯厅','沿侧窗走向木饰面电梯。铜色压条、窗影和连续地面嵌线一直延伸到门口。')]


def grab(movie, frame, path):
    cmd = [os.environ.get("RHINE_FFMPEG", "ffmpeg"), "-v", "error", "-nostdin", "-xerror",
           "-y", "-threads", "6", "-ss", f"{(frame - 1) / 120:.9f}", "-i", str(movie),
           "-map", "0:v:0", "-an", "-frames:v", "1", "-vf",
           "scale=1920:1080:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt601,format=yuvj444p",
           "-q:v", "2", str(path)]
    subprocess.run(cmd, check=True)
    if not path.exists() or path.stat().st_size < 20000:
        raise RuntimeError(f"Missing or empty frame {frame} from {movie.name}")


def compare(before):
    src = Path(__file__).resolve().parent
    root = src.parents[1] / "output/Court/Refit"
    after = root / "Rhine_Court_4K120.mp4"
    if not before.is_file() or not after.is_file() or before.samefile(after):
        raise ValueError("Supply a distinct time-aligned before film and generate the refit master first")
    frames = root / "Views"
    frames.mkdir(exist_ok=True)
    for i, (frame, title, _) in enumerate(cases, 1):
        for suffix, movie in [("a", before), ("b", after)]:
            grab(movie, frame, frames / f"{i:02}{suffix}.jpg")
        print(i, title, frame, flush=True)
    doc = (src / "refit_compare.html").read_text("utf-8-sig")
    (root / "走廊精修对照.html").write_text(doc.replace("@@SHOTS@@", json.dumps(cases, ensure_ascii=False)), "utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True, help="Original Court film, same 240s timeline")
    compare(parser.parse_args().before)
