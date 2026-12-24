"""Check local Markdown references, portfolio asset paths and SVG syntax offline."""
from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
errors = []
checked = 0


def check_target(source, target):
    global checked
    url = urlsplit(target)
    if url.scheme or url.netloc:
        return
    checked += 1
    path = (source.parent / unquote(url.path)).resolve() if url.path else source
    if not path.is_relative_to(ROOT) or not path.exists():
        errors.append(f"{source.name}: missing local target {target}")
    elif url.fragment and path.suffix == ".md":
        headings = re.findall(r"^#{1,6} +(.+)$", path.read_text(encoding="utf-8"), re.M)
        slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
        if unquote(url.fragment) not in slugs:
            errors.append(f"{source.name}: missing heading {target}")


for doc in ROOT.rglob("*.md"):
    markdown = doc.read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)\s]+)\)", markdown):
        check_target(doc, link)

meta = ROOT / "metadata.json"
data = json.loads(meta.read_text(encoding="utf-8"))
for target in [*data["assets"].values(), data["verification"]]:
    check_target(meta, target)

for image in ROOT.rglob("*.svg"):
    if ET.parse(image).getroot().tag != "{http://www.w3.org/2000/svg}svg":
        errors.append(f"Invalid SVG root in {image.name}")

if errors:
    raise SystemExit("\n".join(errors))
print(f"Passed {checked} local references, portfolio metadata and SVG parsing.")
