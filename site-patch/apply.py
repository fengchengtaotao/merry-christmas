#!/usr/bin/env python3
"""把定制照片挂进构建产物：注入相册数据，并让默认相册只显示这些照片。"""
import json
import pathlib
import sys

site = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
repo = pathlib.Path(__file__).resolve().parent.parent
photos = json.loads((repo / "site-patch" / "photos.json").read_text(encoding="utf-8"))

for item in photos:
    fname = item["url"].rsplit("/", 1)[-1]
    if not (site / "photos" / fname).exists():
        sys.exit("error: photos/%s missing" % fname)

lines = ",\n".join(
    '        { id: "%s", name: "%s", url: "%s", default: true }'
    % (p["id"], p["name"], p["url"])
    for p in photos
)
snippet = (
    "    <script>\n"
    "      window.__CUSTOM_PHOTOS__ = [\n"
    + lines
    + "\n      ];\n"
    "    </script>\n"
)

html_path = site / "index.html"
html = html_path.read_text(encoding="utf-8")
if "__CUSTOM_PHOTOS__" not in html:
    marker = '    <script type="module"'
    index = html.index(marker)
    html = html[:index] + snippet + html[index:]
    html_path.write_text(html, encoding="utf-8")

patched = 0
for js_path in sorted((site / "assets").glob("index-*.js")):
    text = js_path.read_text(encoding="utf-8")
    if "useState(lg)" in text:
        text = text.replace(
            "useState(lg)",
            "useState(()=>[...(window.__CUSTOM_PHOTOS__||[]) ])",
            1,
        )
        text = text.replace(
            "添加照片后，相框会出现在树旁。照片仅保存在当前浏览器。",
            "树旁的金色相框就是这些照片，点一下可以翻转放大。",
            1,
        )
        js_path.write_text(text, encoding="utf-8")
        patched += 1

if patched != 1:
    sys.exit("error: expected exactly one index bundle to patch, got %d" % patched)

print("bundle patched:", patched)
