"""Review the exact Git index, including unchanged entries, without uploading anything."""
import re
import subprocess as sp
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOW = re.compile(
    r"(?:\.gitignore|\.gitattributes|README\.md|workflow\.py|requirements\.txt|"
    r"docs/[\w-]+\.md|docs/prompt-desk\.html|assets/(?:desk|gallery|hero_02|hero_09|hero_13|hero_14|labProof|refit-(?:garden|entry|office|research))\.jpg|"
    r"assets/(?:lift|court)\.svg|examples/(?:case\.json|locations\.csv|doors\.csv|refit\.json|chapters\.csv|passages\.csv)|profiles/film\.json|"
    r"prompts/[\w-]+\.md|tools/[\w-]+\.(?:html|py)|tests/[\w-]+\.(?:py|cjs)|"
    r"pipeline/src/(?:\w+\.py|grade\.json)|pipeline/(?:Court|Tour)/src/[\w-]+\.(?:glsl|py|vert|html|cjs))"
)
PRIVATE = re.compile(
    r"(?i)\b[A-Z]:[\\/]|/(?:Users|home)/[\w.-]+/|"
    r"github_pat_[0-9a-z_]{20,}|gh[pousr]_[0-9a-z]{20,}|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"(?<!\w)(?:password|access_token|api_key)\s*[:=]\s*['" + '"' + r"][^'\" ]{8,}"
)


def git(*args):
    return sp.check_output(["git", *args], cwd=ROOT)


def main():
    paths = git("ls-files", "--stage", "-z").decode().strip("\0").split("\0")
    problems = []
    images = []
    total = 0
    for line in paths:
        attrs, name = line.split("\t", 1)
        mode, blob, stage = attrs.split()
        if mode not in {"100644", "100755"} or stage != "0" or not ALLOW.fullmatch(name):
            problems.append(name + " — unexpected file or conflict")
            continue
        size = int(git("cat-file", "-s", blob))
        if size > 1_500_000:
            problems.append(name + " — size exceeds review threshold")
            continue
        total += size
        raw = git("cat-file", "blob", blob)
        if name.endswith(".jpg"):
            if not raw.startswith(b"\xff\xd8") or b"Exif\0\0" in raw:
                problems.append(name + " — check JPEG metadata")
            images.append(name)
            continue
        text = raw.decode("utf-8-sig")
        if PRIVATE.search(text) or "\x00" in text:
            problems.append(name + " — check private values or binary content")
    if problems:
        raise SystemExit("\n".join(problems))
    print(f"Git index: {len(paths)} files, {total:,} bytes. Review images visually:")
    print(*images, sep="\n")


if __name__ == "__main__":
    main()
