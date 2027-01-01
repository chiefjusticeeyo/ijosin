// ----- Ijosin -----
// Turns SOC PowerPoint hymns read in the main process (see electron/ijosin/socPpt.ts) into shows:
// each slide shows its sheet-music picture (as a picture in the slide, not a background), with the hymn title and number placed where PowerPoint had them.

import { uid } from "uid"
import type { Item, Slide, SlideData } from "../../types/Show"
import { ShowObj } from "../classes/Show"
import { checkName } from "../components/helpers/show"
import { createCategory, setTempShows } from "../converters/importHelpers"
import { hymnPictureItem } from "./hymnMedia"
import { applySongbookNumber } from "./songbook"

type Box = { top: number; left: number; right: number; bottom: number }
type SocPptHymn = { name: string; title: string; number: string; width: number; height: number; slides: { image: string; texts: { text: string; box: Box }[] }[] }

export function convertSocPpt(data: { name?: string; content: string }[]) {
    const shows: { id: string; show: any }[] = []
    for (const file of data) {
        let hymn: SocPptHymn
        try {
            hymn = JSON.parse(file.content)
        } catch {
            continue
        }
        if (!hymn?.slides?.length) continue

        const categoryId = createCategory("Converted", "presentation", { isArchive: true })
        const layoutId = uid()
        const showId = uid()
        const show = new ShowObj(false, categoryId, layoutId, new Date().getTime(), false)
        const label = hymn.number ? `${hymn.number} ${hymn.title || hymn.name}` : hymn.name
        show.name = checkName(hymn.title || hymn.name, showId)
        applySongbookNumber(show, label)

        // the picture fills the output height (contain), so place the text the same way
        const scale = 1080 / (hymn.height || 4320)
        const offsetX = (1920 - (hymn.width || 5760) * scale) / 2

        const slides: { [key: string]: Slide } = {}
        const layoutSlides: SlideData[] = []
        const parentId = uid()
        hymn.slides.forEach((s, i) => {
            const slideId = i === 0 ? parentId : uid()
            const items: Item[] = s.texts.map((t) => {
                const h = (t.box.bottom - t.box.top) * scale
                const isRight = t.box.left > (hymn.width || 5760) / 2
                return {
                    type: "text",
                    textFit: "none",
                    style: `top:${Math.round(t.box.top * scale)}px;left:${Math.round(offsetX + t.box.left * scale)}px;height:${Math.round(h)}px;width:${Math.round((t.box.right - t.box.left) * scale)}px;`,
                    align: "align-items: flex-start;",
                    lines: t.text.split("\n").map((line) => ({ align: isRight ? "text-align: right;" : "text-align: left;", text: [{ value: line, style: `font-size: ${Math.max(20, Math.round(h * 0.7))}px;font-family: Times New Roman;font-weight: bold;color: #000000;line-height: 1.1;` }] }))
                } as Item
            })
            // the picture sits in the slide (not the background), so it clears when something else is shown
            items.unshift(hymnPictureItem(s.image) as Item)
            slides[slideId] = { group: i === 0 ? "." : null, color: i === 0 ? "" : null, settings: {}, notes: "", items }
            const layoutData = {}
            if (i === 0) {
                slides[slideId].children = []
                layoutSlides.push({ id: slideId, ...layoutData, children: {} })
            } else {
                slides[parentId].children!.push(slideId)
                layoutSlides[0].children![slideId] = layoutData
            }
        })
        show.slides = slides
        show.layouts[layoutId].slides = layoutSlides
        shows.push({ id: showId, show })
    }
    if (shows.length) setTempShows(shows, { suppressFinishedToast: true })
}
