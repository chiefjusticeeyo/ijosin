// ----- Ijosin -----
// Reads Songs of the Church PowerPoint 97-2003 (.ppt) files directly, with no PowerPoint or LibreOffice:
// each slide's picture (PNG or JPEG) comes out in slide order, with the hymn title and number from the slide text.

import fs from "fs"
import path from "path"
import { createFolder, getDataFolderPath } from "../utils/files"

type Box = { top: number; left: number; right: number; bottom: number }
export type SocPptSlide = { image: string; texts: { text: string; box: Box }[] }
export type SocPptHymn = { name: string; title: string; number: string; width: number; height: number; slides: SocPptSlide[] }

// --- compound file (OLE) reader ---
function readCompoundFile(buf: Buffer): Map<string, Buffer> {
    if (buf.length < 512 || buf.readUInt32LE(0) !== 0xe011cfd0) throw new Error("not a compound file")
    const sectorSize = 1 << buf.readUInt16LE(30)
    const miniSectorSize = 1 << buf.readUInt16LE(32)
    const firstDirSector = buf.readInt32LE(48)
    const miniCutoff = buf.readUInt32LE(56)
    const firstMiniFat = buf.readInt32LE(60)
    let difatSector = buf.readInt32LE(68)
    const sectorOffset = (id: number) => (id + 1) * sectorSize
    const fatSectors: number[] = []
    for (let i = 0; i < 109; i++) {
        const s = buf.readInt32LE(76 + i * 4)
        if (s >= 0) fatSectors.push(s)
    }
    let guard = 0
    while (difatSector >= 0 && guard++ < 10000) {
        const o = sectorOffset(difatSector)
        for (let i = 0; i < sectorSize / 4 - 1; i++) {
            const s = buf.readInt32LE(o + i * 4)
            if (s >= 0) fatSectors.push(s)
        }
        difatSector = buf.readInt32LE(o + sectorSize - 4)
    }
    const fat: number[] = []
    for (const s of fatSectors) {
        const o = sectorOffset(s)
        for (let i = 0; i < sectorSize / 4; i++) fat.push(buf.readInt32LE(o + i * 4))
    }
    const chain = (start: number, table: number[]) => {
        const out: number[] = []
        let s = start
        while (s >= 0 && s < table.length && out.length < table.length) {
            out.push(s)
            s = table[s]
        }
        return out
    }
    const readChain = (start: number) => Buffer.concat(chain(start, fat).map((s) => buf.subarray(sectorOffset(s), sectorOffset(s) + sectorSize)))

    const dir = readChain(firstDirSector)
    const entries: { name: string; type: number; start: number; size: number }[] = []
    for (let o = 0; o + 128 <= dir.length; o += 128) {
        const nameLen = dir.readUInt16LE(o + 64)
        const name = dir.subarray(o, o + Math.max(0, nameLen - 2)).toString("utf16le")
        entries.push({ name, type: dir[o + 66], start: dir.readInt32LE(o + 116), size: dir.readUInt32LE(o + 120) })
    }
    const root = entries[0]
    const miniStream = root && root.start >= 0 ? readChain(root.start) : Buffer.alloc(0)
    const miniFat: number[] = []
    if (firstMiniFat >= 0) {
        const mf = readChain(firstMiniFat)
        for (let i = 0; i + 4 <= mf.length; i += 4) miniFat.push(mf.readInt32LE(i))
    }
    const streams = new Map<string, Buffer>()
    for (const e of entries) {
        if (e.type !== 2) continue
        let data: Buffer
        if (e.size < miniCutoff) data = Buffer.concat(chain(e.start, miniFat).map((s) => miniStream.subarray(s * miniSectorSize, (s + 1) * miniSectorSize)))
        else data = readChain(e.start)
        streams.set(e.name, data.subarray(0, e.size))
    }
    return streams
}

// --- PowerPoint records ---
type Rec = { type: number; inst: number; ver: number; start: number; len: number; children: Rec[] }
function readRecords(buf: Buffer, start: number, end: number, depth = 0): Rec[] {
    const out: Rec[] = []
    let i = start
    while (i + 8 <= end) {
        const verInst = buf.readUInt16LE(i)
        const rec: Rec = { ver: verInst & 0xf, inst: verInst >> 4, type: buf.readUInt16LE(i + 2), len: buf.readUInt32LE(i + 4), start: i + 8, children: [] }
        if (rec.start + rec.len > end) rec.len = Math.max(0, end - rec.start)
        if (rec.ver === 0xf && depth < 20) rec.children = readRecords(buf, rec.start, rec.start + rec.len, depth + 1)
        out.push(rec)
        i = rec.start + rec.len
    }
    return out
}
function walk(recs: Rec[], fn: (r: Rec, parent: Rec | null) => void, parent: Rec | null = null) {
    for (const r of recs) {
        fn(r, parent)
        walk(r.children, fn, r)
    }
}

function blipToImage(pictures: Buffer, offset: number): { ext: string; data: Buffer } | null {
    if (offset < 0 || offset + 8 > pictures.length) return null
    const inst = pictures.readUInt16LE(offset) >> 4
    const type = pictures.readUInt16LE(offset + 2)
    const len = pictures.readUInt32LE(offset + 4)
    const body = pictures.subarray(offset + 8, offset + 8 + len)
    let ext = ""
    let twoUids = false
    if (type === 0xf01e) {
        ext = "png"
        twoUids = inst === 0x6e1
    } else if (type === 0xf01d || type === 0xf02a) {
        ext = "jpg"
        twoUids = inst === 0x46b || inst === 0x6e3
    } else return null
    const data = body.subarray(16 + (twoUids ? 16 : 0) + 1)
    const isPng = data.subarray(0, 4).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47]))
    const isJpg = data[0] === 0xff && data[1] === 0xd8
    if ((ext === "png" && !isPng) || (ext === "jpg" && !isJpg)) return null
    return { ext, data }
}

export function readSocPpt(filePath: string): SocPptHymn | null {
    const streams = readCompoundFile(fs.readFileSync(filePath))
    const doc = streams.get("PowerPoint Document")
    const currentUser = streams.get("Current User")
    const pictures = streams.get("Pictures")
    if (!doc || !currentUser || !pictures) return null

    // persist directory, newest edit first
    const persist = new Map<number, number>()
    const readPersistDir = (o: number) => {
        const len = doc.readUInt32LE(o + 4)
        let j = o + 8
        while (j + 4 <= o + 8 + len) {
            const h = doc.readUInt32LE(j)
            const id = h & 0xfffff
            const count = h >>> 20
            j += 4
            for (let k = 0; k < count && j + 4 <= doc.length; k++, j += 4) if (!persist.has(id + k)) persist.set(id + k, doc.readUInt32LE(j))
        }
    }
    let editOffset = currentUser.readUInt32LE(16)
    let docPersistId = -1
    let guard = 0
    while (editOffset > 0 && editOffset + 28 <= doc.length && guard++ < 1000) {
        if (doc.readUInt16LE(editOffset + 2) !== 0x0ff5) break
        const atom = editOffset + 8
        if (docPersistId < 0) docPersistId = doc.readUInt32LE(atom + 16)
        readPersistDir(doc.readUInt32LE(atom + 12))
        editOffset = doc.readUInt32LE(atom + 8)
    }
    const docOffset = persist.get(docPersistId)
    if (docOffset === undefined) return null
    const docRec = readRecords(doc, docOffset, docOffset + 8 + doc.readUInt32LE(docOffset + 4))

    let width = 5760
    let height = 4320
    const slideIds: number[] = []
    const blips: number[] = [] // picture offsets, by index (pib - 1)
    walk(docRec, (r, parent) => {
        if (r.type === 0x03e9 && r.len >= 8) {
            width = doc.readInt32LE(r.start)
            height = doc.readInt32LE(r.start + 4)
        }
        if (r.type === 0x03f3 && parent?.type === 0x0ff0 && parent.inst === 0) slideIds.push(doc.readUInt32LE(r.start))
        if (r.type === 0xf007 && r.len >= 36) blips.push(doc.readUInt32LE(r.start + 28))
    })
    if (!slideIds.length || !blips.length) return null

    const saved = new Map<number, string>()
    const outFolder = createFolder(path.join(getDataFolderPath("imports", "SOC"), path.basename(filePath, path.extname(filePath)).replace(/[<>:"/\\|?*\x00-\x1f]/g, "").trim() || "hymn"))
    const slides: SocPptSlide[] = []
    let title = ""
    let number = ""
    for (const id of slideIds) {
        const so = persist.get(id)
        if (so === undefined || so + 8 > doc.length) continue
        const slideRecs = readRecords(doc, so, so + 8 + doc.readUInt32LE(so + 4))
        let pib = -1
        let pibArea = -1
        const texts: { text: string; box: Box }[] = []
        walk(slideRecs, (r) => {
            if (r.type !== 0xf004) return // one shape
            let box: Box | null = null
            let shapePib = -1
            let text = ""
            walk(r.children, (c) => {
                if (c.type === 0xf010) {
                    if (c.len === 8) box = { top: doc.readInt16LE(c.start), left: doc.readInt16LE(c.start + 2), right: doc.readInt16LE(c.start + 4), bottom: doc.readInt16LE(c.start + 6) }
                    else if (c.len >= 16) box = { top: doc.readInt32LE(c.start), left: doc.readInt32LE(c.start + 4), right: doc.readInt32LE(c.start + 8), bottom: doc.readInt32LE(c.start + 12) }
                }
                if (c.type === 0xf00b) {
                    for (let k = 0; k < c.inst && c.start + k * 6 + 6 <= c.start + c.len; k++) {
                        const pid = doc.readUInt16LE(c.start + k * 6)
                        if ((pid & 0x3fff) === 0x0104) shapePib = doc.readUInt32LE(c.start + k * 6 + 2)
                    }
                }
                if (c.type === 0x0fa0) text += doc.subarray(c.start, c.start + c.len).toString("utf16le")
                if (c.type === 0x0fa8) text += doc.subarray(c.start, c.start + c.len).toString("latin1")
            })
            const b = box as Box | null
            if (shapePib > 0 && b) {
                const area = (b.right - b.left) * (b.bottom - b.top)
                if (area > pibArea) {
                    pibArea = area
                    pib = shapePib
                }
            }
            if (text.trim() && b) texts.push({ text: text.replace(/\r/g, "\n").trim(), box: b })
        })
        if (pib < 1 || pib > blips.length) continue
        if (!saved.has(pib)) {
            const img = blipToImage(pictures, blips[pib - 1])
            if (!img) return null
            const p = path.join(outFolder, `picture-${pib}.${img.ext}`)
            fs.writeFileSync(p, img.data)
            saved.set(pib, p)
        }
        for (const t of texts) {
            if (!number && /^\d{1,4}[a-z]?$/i.test(t.text) && t.box.left > width / 2) number = t.text.toLowerCase()
            else if (!title && t.box.top < height / 6 && t.box.left < width / 2) title = t.text.replace(/\s+/g, " ")
        }
        slides.push({ image: saved.get(pib)!, texts })
    }
    if (!slides.length) return null
    return { name: path.basename(filePath, path.extname(filePath)), title, number, width, height, slides }
}
