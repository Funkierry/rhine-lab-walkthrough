"""Fast regression checks. No media, GPU, Blender or network required."""
import ast
import csv
import json
import re
import tempfile
import unittest
from pathlib import Path

import workflow as w
from tools.build_desk import generate
from tools.case_report import diagram
from tools.refit_report import tables
from pipeline.src.sequence import validate


class Workflow(unittest.TestCase):
    def test_all_prompts(self):
        p = w.read_profile()
        p["project"] = "试验空间"
        results = w.build_prompts(p)
        self.assertEqual(9, len(results))
        self.assertTrue(all("试验空间" in text and "{{" not in text for text in results.values()))
        self.assertEqual(set(w.KEYS), set(w.SLOTS.findall("\n".join(w.templates().values()))))

    def test_bad_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "test.json"
            for change in ({"duration": 0}, {"fps": True}, {"extra": "?"}, {"route": " "},
                           {"workspace": "{{missing}}"}, {"resolution": "0 x 1"}):
                file.write_text(json.dumps(w.read_profile() | change), encoding="utf-8")
                with self.assertRaises(ValueError):
                    w.read_profile(file)

    def test_desk_is_current(self):
        self.assertEqual(generate(), (w.ROOT / "docs/prompt-desk.html").read_text(encoding="utf-8"))

    def test_render_plan(self):
        jobs = w.steps("full")
        self.assertEqual(12, len([j for j in jobs if "pipeline/src/build.py" in j]))
        self.assertTrue(all((w.ROOT / (j[j.index("-P")+1] if "-P" in j else j[2])).is_file() for j in jobs))
        self.assertEqual(w.steps("render", 9)[0][-2:], ["native", "9"])
        with self.assertRaises(ValueError):
            w.steps("full", 9)
        with self.assertRaises(ValueError):
            w.steps("render", 14)
        self.assertNotIn("native", [a for cmd in w.steps("demo") for a in cmd])

    def test_refit_stages(self):
        jobs = w.steps("refit")
        self.assertEqual(jobs, [cmd for stage in w.REFIT_STAGES[1:] for cmd in w.steps(stage)])
        self.assertEqual(list(w.ROOMS), [int(j[-1]) for j in jobs if "pipeline/src/build.py" in j])
        self.assertTrue(all((w.ROOT / (j[j.index("-P")+1] if "-P" in j else j[2])).is_file() for j in jobs))
        self.assertEqual(["audit", "capture"], [cmd[-1] for cmd in w.steps("refit-check")])
        self.assertTrue(all(w.COURT+"Refit/Promenade.blend" in cmd for cmd in w.steps("refit-check")))
        self.assertEqual(w.steps("refit-render", 12)[0][-2:], ["produce", "12"])
        self.assertNotIn("produce", w.steps("refit-preview")[0])
        for stage, n in [("refit-render", 0), ("refit-render", 13), ("refit", 1)]:
            with self.assertRaises(ValueError):
                w.steps(stage, n)

    def test_refit_examples(self):
        ex = w.ROOT / "examples"
        case = json.loads((ex / "refit.json").read_text("utf-8-sig"))
        with (ex / "chapters.csv").open(encoding="utf-8-sig", newline="") as f:
            chapters = list(csv.reader(f))[1:]
        with (ex / "passages.csv").open(encoding="utf-8-sig", newline="") as f:
            gates = list(csv.reader(f))[1:]
        self.assertEqual(w.read_profile()["route"].replace(" ", "").split("→"),
                         [r[1].replace(" ", "") for r in chapters])
        self.assertEqual(case["chapters"], len(chapters))
        self.assertEqual([1] + [int(r[3])+1 for r in chapters[:-1]], [int(r[2]) for r in chapters])
        self.assertEqual(int(chapters[-1][3]), case["checks"]["decoded_4k"])
        self.assertEqual(case["fps"] * case["seconds"], case["frames"])
        self.assertEqual(case["crossings"], len(gates))
        doors = [r for r in gates if r[0].startswith("D")]
        self.assertEqual(case["door_cycles"], len(doors))
        self.assertEqual({"D06", "D17"}, {r[0] for r in doors if sum(d[0] == r[0] for d in doors) == 2})
        self.assertNotIn("D22", [r[0] for r in gates])
        self.assertLess(int(doors[-2][-1]), case["lift_frames"][0])
        self.assertLess(case["lift_frames"][1], int(doors[-1][1]))
        for r in gates:
            numbers = [int(v) for v in r[1:] if v]
            self.assertEqual(numbers, sorted(numbers))
            self.assertEqual(7 if r[0].startswith("D") else 3, len(numbers))

    def test_refit_rejects_early_closure(self):
        walk = dict(frames=120, sections=[["room", 1]], events=[["01", 2, 12, 20, 28, 45]])
        check = dict(thresholds=[dict(gate="01", moving=True, first=14, last=24, centre=20, min_open=1.0)])
        self.assertEqual(tables(walk, check, 120)[1][0][0], "D01")
        check["thresholds"][0]["last"] = 30
        with self.assertRaises(ValueError):
            tables(walk, check, 120)

    def test_chapters_and_doors(self):
        ex = w.ROOT / "examples"
        case = json.loads((ex / "case.json").read_text())
        with (ex / "locations.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))[1:]
        self.assertEqual(len(rows), case["main"]["chapters"])
        self.assertEqual([1] + [int(r[3])+1 for r in rows[:-1]], [int(r[2]) for r in rows])
        self.assertEqual(int(rows[-1][3]), case["frames"])
        with (ex / "doors.csv").open(encoding="utf-8-sig", newline="") as f:
            doors = list(csv.reader(f))[1:]
        self.assertEqual(len(doors), case["gates"])
        for r in doors:
            a,b,c,d = map(int, r[3:7])
            self.assertTrue(0 < a < b < c < d <= case["frames"])
        self.assertEqual(diagram(case), (w.ROOT/"assets/lift.svg").read_text(encoding="utf-8"))
        case["elevator"]["handoff"] = case["elevator"]["exit"][-1]
        with self.assertRaises(ValueError):
            diagram(case)

    def test_gap_detection(self):
        s = dict(frames=120, seconds=1, cuts=[0,120], metres=1,
                 rooms=[dict(a=1, b=120, metres=1, name="R", room_start=.1)])
        self.assertEqual(len(validate(s)), 1)
        s["rooms"][0]["a"] = 2
        with self.assertRaises(ValueError):
            validate(s)

    def test_sources(self):
        for directory in ("tools", "pipeline/src", "pipeline/Tour/src", "pipeline/Court/src"):
            for file in (w.ROOT/directory).glob("*.py"):
                ast.parse(file.read_text("utf-8-sig"), filename=file.name)

    def test_relative_links(self):
        for name in ("README.md", "docs/*.md", "prompts/*.md"):
            for f in w.ROOT.glob(name):
                for link in re.findall(r"\]\(([^)\n]+)\)", f.read_text("utf-8-sig")):
                    if not link.startswith(("https://", "#")):
                        target = (f.parent / link.split("#")[0]).resolve()
                        self.assertTrue(target.is_relative_to(w.ROOT) and target.exists(), f"{f.name} → {link}")


if __name__ == "__main__":
    unittest.main()
