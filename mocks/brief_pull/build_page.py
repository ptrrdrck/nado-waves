"""`lab/pull.html`: the real page, the lab's switches after it (README.md)."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from forecast import publish  # noqa: E402


def once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise SystemExit(f"{text.count(old)} matches, wanted 1: {old!r}")
    return text.replace(old, new)


def build() -> str:
    page = publish.wrap(publish.repoint(publish.PAGE_SOURCE.read_text(encoding="utf-8")), app_title="Pull test")
    # It lives in lab/, its data and vendor/ beside the live page above it.
    page = once(page, "<head>", '<head>\n<base href="../">\n<meta name="robots" content="noindex">')
    page = once(page, "new URL(url, location.href)", "new URL(url, document.baseURI)")
    page = once(page, "new URL(SEABED, location.href)", "new URL(SEABED, document.baseURI)")
    own, lab = ((HERE / name).read_text(encoding="utf-8") for name in ("pull.js", "lab.js"))
    return once(page, "</body>", f"<script>\n{own}\n{lab}\n</script>\n</body>")


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(build(), encoding="utf-8")
