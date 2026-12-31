// ----- Ijosin -----
// Songs of the Church (SOC) support: churches import SOC PowerPoint or PDF files they already have.
// If a file name starts with a number (for example "45 Amazing Grace.pdf", "SOC 045.pptx" or "SOC-45 Title.pdf"),
// the show gets that number, so the operator can type the number in search to call it up.

import type { Show } from "../../types/Show"
import { createCategory } from "../converters/importHelpers"

export const SOC_DOWNLOAD_PAGE = "https://sheetmusicinternational.com/church_music"

// pattern: optional "SOC" or "Songs of the Church", optional "#", "No." or "No", then the number at the start of the name
const SOC_PATTERN = /^\s*(?:(soc|songs\s+of\s+the\s+church)(?=[\s._#-]|\d)[\s._#-]*)?(?:no\.?\s*|#\s*)?0*(\d{1,4}(?:[a-d](?![a-z]))?)(?!\d)[\s._)-]*(.*)$/i

// files picked with the "SOC" buttons count as SOC even without "SOC" in the name, for 10 minutes
let socImportUntil = 0
export function markSocImport(minutes = 10) {
    socImportUntil = Date.now() + minutes * 60 * 1000
}

export function getSongbookNumber(fileName: string): { number: string; title: string; isSOC: boolean } | null {
    const name = (fileName || "").replace(/\.(pptx?|pptm|pdf)$/i, "")
    const match = name.match(SOC_PATTERN)
    if (!match) return null
    const digits = match[2].replace(/[a-d]$/i, "")
    const number = String(Number(digits)) + match[2].slice(digits.length).toLowerCase()
    if (!Number(digits) || Number(digits) > 1500) return null
    const title = (match[3] || "").replace(/[_]+/g, " ").replace(/[\s-]*f?soc(?:[\s-]*\d+)?(?:\s*\(\d+\))?\s*$/i, "").trim()
    return { number, title, isSOC: !!match[1] }
}

// gives an imported show its SOC number and puts it in the "Songs of the Church" category
export function applySongbookNumber(show: Show, fileName: string) {
    const found = getSongbookNumber(fileName)
    if (!found) return show
    if (!found.isSOC && Date.now() > socImportUntil) return show

    show.quickAccess = { ...(show.quickAccess || {}), number: found.number }
    show.meta = { ...(show.meta || {}), number: found.number }
    if (found.title) show.meta.title = found.title
    show.name = `SOC ${found.number}${found.title ? " " + found.title : ""}`
    show.category = createCategory("Songs of the Church", "song")
    return show
}
