#!/usr/bin/env python3
"""把定制照片挂进构建产物：注入相册数据并默认相册改为只显示自定义照片。"""
import pathlib
import sys

site = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site")

for name in ("memory-%d.webp" % i for i in range(1, 6)):
    if not (site / "photos" / name).exists():
        sys.exit("error: photos/%s missing" % name)

snippet = """    <script>
      window.__CUSTOM_PHOTOS__ = [
        { id: "custom-1", name: "我们的照片", url: "./photos/memory-1.webp", default: true },
        { id: "custom-2", name: "我们的合照", url: "./photos/memory-2.webp", default: true },
        { id: "custom-3", name: "手绘史迪奇", url: "./photos/memory-3.webp", default: true },
        { id: "custom-4", name: "快乐", url: "./photos/memory-4.webp", default: true },
        { id: "custom-5", name: "镜子自拍", url: "./photos/memory-5.webp", default: true }
      ];
    </script>
"""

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
