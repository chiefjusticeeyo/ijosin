"""Turn starter-hymns.txt into Hymnthem/FreeShow .show files.
Usage: python3 -I hymns_to_show.py <starter-hymns.txt> <out_dir>"""
import json, os, sys, hashlib, re
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
STYLE = "top:88px;left:50px;height:904px;width:1820px;"
def hid(*parts): return hashlib.sha1("|".join(parts).encode()).hexdigest()[:11]
text = open(src, encoding="utf-8").read()
blocks = re.split(r"^## ", text, flags=re.M)[1:]
for num, block in enumerate(blocks, 1):
    head, _, body = block.partition("\n")
    title, author, year = [x.strip() for x in head.split("|")]
    stanzas = [s.strip() for s in body.strip().split("\n\n") if s.strip()]
    slides, order = {}, []
    chorus_id = None
    verse_n = 0
    for st in stanzas:
        lines = st.split("\n")
        is_chorus = lines[0].strip().lower() == "chorus:"
        if is_chorus: lines = lines[1:]
        # long stanzas (8 lines) split into two slides of 4 lines
        chunks = [lines[i:i+4] for i in range(0, len(lines), 4)] if len(lines) > 6 else [lines]
        items_for = lambda ls: [{"type": "text", "style": STYLE, "lines": [{"align": "", "text": [{"value": l.strip(), "style": "font-size: 100px;"}]} for l in ls]}]
        if is_chorus:
            chorus_id = hid(title, "chorus")
            first = chorus_id
            slides[first] = {"group": "Chorus", "color": "", "globalGroup": "chorus", "settings": {}, "notes": "", "items": items_for(chunks[0])}
        else:
            verse_n += 1
            first = hid(title, "v", str(verse_n))
            slides[first] = {"group": "Verse", "color": "", "globalGroup": "verse", "settings": {}, "notes": "", "items": items_for(chunks[0])}
        children = []
        for j, ch in enumerate(chunks[1:], 1):
            cid = hid(first, "c", str(j)); children.append(cid)
            slides[cid] = {"group": None, "color": None, "settings": {}, "notes": "", "items": items_for(ch)}
        if children: slides[first]["children"] = children
        if is_chorus:
            order.append(first)
        else:
            order.append(first)
            if chorus_id and chorus_id not in [first]: order.append(chorus_id)
    # if the chorus came after verse 1 in the file, make sure every later verse is followed by it
    if chorus_id:
        seq, verses = [], [k for k in order if k != chorus_id]
        seen = []
        for k in verses:
            if k in seen: continue
            seen.append(k); seq += [k, chorus_id]
        order = seq
    layout_id = hid(title, "layout")
    show_id = hid(title, "show")
    show = {
        "name": title, "category": "song", "private": False,
        "settings": {"activeLayout": layout_id, "template": "default"},
        "timestamps": {"created": 1798761600000, "modified": None, "used": None},
        "quickAccess": {"number": f"H{num}"},
        "meta": {"title": title, "author": author, "number": f"H{num}", "copyright": f"Public domain ({year})"},
        "slides": slides,
        "layouts": {layout_id: {"name": "Default", "notes": "", "slides": [{"id": k} for k in order]}},
        "media": {}, "origin": "hymnthem-starter"
    }
    fname = re.sub(r'[/\\?%*:|"<>]', "", title)
    json.dump([show_id, show], open(os.path.join(out, fname + ".show"), "w", encoding="utf-8"), ensure_ascii=False)
print(len(blocks), "hymns written")
