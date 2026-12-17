"""Prompt compiler and command runner for the Rhine Lab case study. Python 3.11+."""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess as sp
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROFILE = ROOT / "profiles/film.json"
TOUR = "pipeline/Tour/src/"
KEYS = ("project", "duration", "fps", "resolution", "route", "look", "audio", "workspace", "constraints")
SLOTS = re.compile(r"\{\{([a-zA-Z_][a-zA-Z_0-9]*)\}\}")
ROOMS = (*range(1, 12), 13)


def read_profile(path=PROFILE):
    data = json.loads(Path(path).read_text("utf-8-sig"))
    if not isinstance(data, dict) or set(data) != set(KEYS):
        raise ValueError("项目参数须与 profiles/film.json 的九个字段一致")
    for k, v in data.items():
        if k in ("duration", "fps"):
            if type(v) is not int or v <= 0:
                raise ValueError(f"{k} 须为正整数")
        elif not isinstance(v, str) or not v.strip() or "{{" in v or "}}" in v:
            raise ValueError(f"请填写有效的 {k}")
    if not re.fullmatch(r"[1-9]\d*\s*[xX×]\s*[1-9]\d*", data["resolution"]):
        raise ValueError("分辨率示例为 3840 × 2160")
    return data


def templates():
    files = sorted((ROOT / "prompts").glob("[0-9][0-9]-*.md"))
    if [p.name[:2] for p in files] != [f"{i:02}" for i in range(9)]:
        raise ValueError("需要 00 至 08 共九份阶段提示词")
    result = {}
    for p in files:
        raw = p.read_text("utf-8-sig").strip()
        used = set(SLOTS.findall(raw))
        if not used or used - set(KEYS) or any(c in SLOTS.sub("", raw) for c in ("{{", "}}")):
            raise ValueError(f"{p.name} 的变量不完整或无法识别")
        result[p.name] = raw
    return result


def build_prompts(profile):
    return {name: SLOTS.sub(lambda m: str(profile[m[1]]), raw) + "\n"
            for name, raw in templates().items()}


def export(profile):
    docs = build_prompts(profile)
    dest = ROOT / "build/prompts"
    dest.mkdir(exist_ok=True, parents=True)
    for name, text in docs.items():
        (dest / name).write_text(text, encoding="utf-8")
    (dest / "all.md").write_text("\n---\n\n".join(docs.values()), encoding="utf-8")
    print(f"已填好 {len(docs)} 份提示词及 all.md，目标 {profile['duration']*profile['fps']:,} 帧")
    print(dest)


COURT = "pipeline/Court/"
REFIT_STAGES = ("refit", "refit-model", "refit-check", "refit-preview", "refit-audio",
                "refit-render", "refit-release", "refit-audit", "refit-edit", "refit-page")


def refit_steps(stage, segment=None):
    """Build the continuous Court model and its media, independent of the Tour timeline."""
    if segment is not None and (stage != "refit-render" or segment not in range(1, 13)):
        raise ValueError("--segment 只用于 refit-render 的第 1 至 12 段")
    blender = os.environ.get("RHINE_BLENDER", "blender")
    base = COURT + "Promenade.blend"
    scene = COURT + "Refit/Promenade.blend"

    def py(tool, *args):
        return [sys.executable, "-B", COURT + "src/" + tool + ".py", *map(str, args)]

    def blend(tool, *args, project=None):
        script = "pipeline/src/build.py" if tool == "build" else COURT + "src/" + tool + ".py"
        return [blender, "-b", project or "--factory-startup", "--python-exit-code", "5",
                "-P", script, "--", *map(str, args)]

    stages = {
        "refit-model": [py("motion"), *[blend("build", i) for i in ROOMS],
                        blend("rooms"), blend("assemble"), blend("refit_build", project=base)],
        "refit-check": [blend("refit_tool", op, project=scene) for op in ("audit", "capture")],
        "refit-preview": [py("refit_tool", "preview", 960, 1055, 4101, 9389, 15477, 19549)],
        "refit-audio": [py("sound_court")],
        "refit-render": [py("refit_tool", "produce", *([segment] if segment else []))],
        "refit-release": [py("refit_master", op) for op in ("pack", "view")],
        "refit-audit": [py("refit_master", "verify"), py("refit_review", "audit"),
                        [sys.executable, "-B", "tools/refit_report.py"]],
        "refit-edit": [blend("refit_review", "edit")],
        "refit-page": [py("refit_review", "page")],
    }
    if stage == "refit":
        return [cmd for commands in stages.values() for cmd in commands]
    return stages[stage]


def steps(stage, segment=None):
    """Return argv arrays. Every stage is explicit, never a shell string."""
    if stage in REFIT_STAGES:
        return refit_steps(stage, segment)
    python = sys.executable
    blender = os.environ.get("RHINE_BLENDER", "blender")
    def py(tool, *args):
        return [python, "-B", TOUR + tool + ".py", *map(str, args)]
    def blend(tool, *args):
        path = "pipeline/src/build.py" if tool == "build" else TOUR + tool + ".py"
        return [blender, "-b", "--factory-startup", "--python-exit-code", "5", "-P",
                path, "--", *map(str, args)]
    motion = [py("motion"), [python, "-B", "pipeline/src/sequence.py"], py("tables")]
    build = [blend("build", i) for i in ROOMS] + [blend("fabric")]
    check = [py("clear_path"), blend("master_blend"), py("sound")]
    preview = [py("shoot", "boards"), py("shoot", "sample"), py("shoot", "preview"),
               py("release", "preview"), py("audit", "preview", "--play"),
               py("atlas"), py("visitor", "--fixture")]
    native = [py("shoot", "native", *([segment] if segment else []))]
    release = [py("release", "master"), py("release", "hd"), blend("timeline"),
               py("atlas"), py("visitor")]
    audit = [py("audit", "main", "--play"), py("audit", "hd"), py("focus_checks"),
             [python, "-B", "tools/case_report.py"]]
    plans = {
        "motion": motion,
        "demo": motion + [blend("build", 5), blend("fabric", 8), py("shoot", "boards", 9)],
        "rooms": build,
        "assemble": check,
        "preview": preview,
        "sample": [py("shoot", "sample")],
        "render": native,
        "release": release,
        "audit": audit,
        "full": motion + build + check + preview + native + release + audit,
    }
    if segment is not None and (stage != "render" or segment not in range(1, 14)):
        raise ValueError("--segment 只用于 render 的第 1 至 13 段")
    return plans[stage]


def run(stage, segment, plan=False):
    commands = steps(stage, segment)
    temp = ROOT / "pipeline/.cache"
    if not plan:
        if os.environ.get("PYTHONOPTIMIZE") not in ("", None, "0") or not __debug__:
            raise ValueError("验收依赖 Python 断言，请关闭优化模式。")
        temp.mkdir(exist_ok=True, parents=True)
    env = dict(os.environ, TEMP=str(temp), TMP=str(temp), TMPDIR=str(temp),
               PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    for i, cmd in enumerate(commands, 1):
        print(f"[{i}/{len(commands)}] {sp.list2cmdline(cmd)}", flush=True)
        if plan:
            continue
        start = time.monotonic()
        code = sp.run(cmd, env=env, cwd=ROOT).returncode
        event = {"stage": stage, "script": cmd[cmd.index("-P")+1] if "-P" in cmd else cmd[2],
                 "args": cmd[cmd.index("--")+1:] if "--" in cmd else cmd[3:],
                 "returncode": code, "elapsed": round(time.monotonic() - start, 3)}
        with (temp / "runs.jsonl").open("a", encoding="utf-8") as fp:
            print(json.dumps(event, ensure_ascii=False), file=fp)
        if code:
            raise RuntimeError(f"{event['script']} 执行失败，退出码 {code}")
        if cmd[2] == TOUR + "clear_path.py":
            report = json.loads((ROOT / "pipeline/Tour/clear.json").read_text("utf-8-sig"))
            if not report["passed"]:
                raise RuntimeError("净空检查未通过，请检查 pipeline/Tour/clear.json")


def doctor():
    import importlib.util
    missing = []
    for name in ("numpy", "scipy", "PIL", "moderngl", "glcontext"):
        ok = importlib.util.find_spec(name) is not None
        print(("OK  " if ok else "--  ") + name)
        if not ok:
            missing.append(name)
    for name in ("blender", "ffmpeg", "ffprobe"):
        exe = os.environ.get("RHINE_" + name.upper(), name)
        path = shutil.which(exe)
        print(name, path or "未找到")
        if not path:
            missing.append(name)
        if path and name == "ffmpeg":
            for option, features in (("-encoders", ["h264_nvenc", "hevc_nvenc"]),
                                     ("-filters", ["scale_cuda", " ass "])):
                info = sp.check_output([path, "-hide_banner", option], text=True, errors="replace")
                missing += [f for f in features if f not in info]
    print(f"剩余 {shutil.disk_usage(ROOT).free/1e9:.1f} GB。仅检查工具与编译选项，实际显卡能力请用 refit-preview 和 refit-render --segment 1 验证。")
    if missing:
        raise ValueError("完整渲染环境缺少 " + ", ".join(missing))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="op", required=True)
    sub.add_parser("doctor")
    p = sub.add_parser("prompts")
    p.add_argument("--profile", type=Path, default=PROFILE)
    for name in ("run", "plan"):
        p = sub.add_parser(name)
        p.add_argument("stage", choices=["motion", "demo", "rooms", "assemble", "sample", "preview",
                                         "render", "release", "audit", "full", *REFIT_STAGES])
        p.add_argument("--segment", type=int)
    args = cli.parse_args()
    if args.op == "prompts":
        export(read_profile(args.profile))
    elif args.op == "doctor":
        doctor()
    else:
        run(args.stage, args.segment, args.op == "plan")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, sp.CalledProcessError) as exc:
        sys.exit(str(exc))
