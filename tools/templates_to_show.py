"""Turn service-templates.txt into Ijosin/FreeShow .show files.
Usage: python3 -I templates_to_show.py <service-templates.txt> <out_dir>"""
import json, os, sys, hashlib, re
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
STYLE = "top:88px;left:50px;height:904px;width:1820px;"
def hid(*parts): return hashlib.sha1("|".join(parts).encode()).hexdigest()[:11]
text = "\n".join(l for l in open(src, encoding="utf-8").read().splitlines() if not l.startswith("#  ") and not (l.startswith("# ") and not l.startswith("## ")))
blocks = re.split(r"^## ", text, flags=re.M)[1:]
for block in blocks:
    title, _, body = block.partition("\n")
    title = title.strip()
    slides_text = [s.strip() for s in body.strip().split("\n\n") if s.strip()]
    slides, layout = {}, []
    parent = hid(title, "p")
    for i, st in enumerate(slides_text):
        items = [{"type": "text", "style": STYLE, "lines": [{"align": "", "text": [{"value": l.strip(), "style": "font-size: 90px;"}]} for l in st.split("\n")]}]
        if i == 0:
            slides[parent] = {"group": title, "color": "#C5A059", "settings": {}, "notes": "", "items": items, "children": []}
        else:
            cid = hid(title, "c", str(i))
            slides[cid] = {"group": None, "color": None, "settings": {}, "notes": "", "items": items}
            slides[parent]["children"].append(cid)
    if not slides[parent]["children"]: del slides[parent]["children"]
    layout_id, show_id = hid(title, "layout"), hid(title, "show")
    show = {
        "name": "Service - " + title, "category": "presentation", "private": False,
        "settings": {"activeLayout": layout_id, "template": "default"},
        "timestamps": {"created": 1798416000000, "modified": None, "used": None},
        "quickAccess": {}, "meta": {"title": title},
        "slides": slides,
        "layouts": {layout_id: {"name": "Default", "notes": "", "slides": [{"id": parent}]}},
        "media": {}, "origin": "ijosin-templates"
    }
    json.dump([show_id, show], open(os.path.join(out, re.sub(r'[/\\?%*:|"<>]', "", "Service - " + title) + ".show"), "w", encoding="utf-8"), ensure_ascii=False)
print(len(blocks), "templates written")
