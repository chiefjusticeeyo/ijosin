import json, sys, os, uuid
BOOKS = ["GEN Genesis","EXO Exodus","LEV Leviticus","NUM Numbers","DEU Deuteronomy","JOS Joshua","JDG Judges","RUT Ruth","1SA 1 Samuel","2SA 2 Samuel","1KI 1 Kings","2KI 2 Kings","1CH 1 Chronicles","2CH 2 Chronicles","EZR Ezra","NEH Nehemiah","EST Esther","JOB Job","PSA Psalms","PRO Proverbs","ECC Ecclesiastes","SNG Song of Solomon","ISA Isaiah","JER Jeremiah","LAM Lamentations","EZK Ezekiel","DAN Daniel","HOS Hosea","JOL Joel","AMO Amos","OBA Obadiah","JON Jonah","MIC Micah","NAM Nahum","HAB Habakkuk","ZEP Zephaniah","HAG Haggai","ZEC Zechariah","MAL Malachi","MAT Matthew","MRK Mark","LUK Luke","JHN John","ACT Acts","ROM Romans","1CO 1 Corinthians","2CO 2 Corinthians","GAL Galatians","EPH Ephesians","PHP Philippians","COL Colossians","1TH 1 Thessalonians","2TH 2 Thessalonians","1TI 1 Timothy","2TI 2 Timothy","TIT Titus","PHM Philemon","HEB Hebrews","JAS James","1PE 1 Peter","2PE 2 Peter","1JN 1 John","2JN 2 John","3JN 3 John","JUD Jude","REV Revelation"]
codes = {b.split(" ",1)[0]:(i+1,b.split(" ",1)[1]) for i,b in enumerate(BOOKS)}
vref, corpus, name, copyright, abbr, outdir = sys.argv[1:7]
local_names = open(sys.argv[7], encoding="utf-8").read().splitlines() if len(sys.argv) > 7 else None
refs = open(vref, encoding="utf-8").read().splitlines()
lines = open(corpus, encoding="utf-8").read().splitlines()
books = {}
prev = None
for ref, text in zip(refs, lines):
    code, cv = ref.split(" ")
    if code not in codes: continue
    c, v = (int(x) for x in cv.split(":"))
    text = text.replace("\u00b6", "").strip()
    if not text: continue
    if text == "<range>":
        # merged with previous verse: label previous verse as a range
        if prev: prev["value"] = prev.get("value", str(prev["number"])).split("-")[0] + "-" + str(v)
        continue
    num, bname = codes[code]
    if local_names: bname = local_names[num - 1].strip()
    b = books.setdefault(num, {"number": num, "name": bname, "abbreviation": code.title(), "chapters": {}})
    ch = b["chapters"].setdefault(c, {"number": c, "verses": []})
    prev = {"number": v, "text": text}
    ch["verses"].append(prev)
out = []
for num in sorted(books):
    b = books[num]; b["chapters"] = [b["chapters"][k] for k in sorted(b["chapters"])]
    out.append(b)
bid = str(uuid.uuid5(uuid.NAMESPACE_URL, "ekklesia-bible-" + abbr)).replace("-","")[:16]
bible = {"name": name, "copyright": copyright, "metadata": {"copyright": copyright, "abbreviation": abbr}, "books": out}
path = os.path.join(outdir, name + ".fsb")
json.dump([bid, bible], open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",",":"))
nv = sum(len(c["verses"]) for b in out for c in b["chapters"])
print(f"{abbr}: {len(out)} books, {nv} verses, id {bid}, {os.path.getsize(path)//1024} KB")
