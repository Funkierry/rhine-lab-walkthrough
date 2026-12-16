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
        for directory in ("tools", "pipeline/src", "pipeline/Tour/src"):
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
