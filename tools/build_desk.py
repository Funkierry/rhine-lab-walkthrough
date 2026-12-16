"""Build a static, offline editor. Reads only the committed profile and template library."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from workflow import read_profile, templates


def generate():
    source = (ROOT / "tools/desk.html").read_text(encoding="utf-8")
    data = json.dumps([read_profile(), templates()], ensure_ascii=False).replace("<", "\\u003c")
    return source.replace("/*__BUNDLE__*/", data)


if __name__ == "__main__":
    dest = ROOT / "docs/prompt-desk.html"
    dest.write_bytes(generate().encode("utf-8"))
    print(dest)
