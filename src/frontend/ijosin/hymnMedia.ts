// ----- Ijosin -----
// Hymn sheet music is shown as a picture inside each slide, not as a slide background.
// A background stays on the screen when the next thing shown has none of its own (a Bible verse, for example),
// so a hymn picture kept as a background would sit behind the verse.

const PICTURE = /\.(png|jpe?g|gif|webp|bmp|tiff?)$/i

export function hymnPictureItem(path: string) {
    return { type: "media", src: path, fit: "contain", style: "top:0px;left:0px;width:1920px;height:1080px;" }
}

// hymns brought in before this fix: move each picture from the background into its slide
export function moveHymnBackgroundsIntoSlides(show: any) {
    if (!show?.layouts || !show.slides || !show.media) return show
    if (!(typeof show.name === "string" && show.name.startsWith("SOC ")) && !show.meta?.number) return show

    const moved: string[] = []
    const move = (slideId: string, data: any) => {
        const backgroundId = data?.background
        const path = backgroundId ? show.media[backgroundId]?.path : ""
        const slide = show.slides[slideId]
        if (!path || !PICTURE.test(path) || !slide) return
        if (!Array.isArray(slide.items)) slide.items = []
        if (!slide.items.some((item: any) => item?.type === "media" && item.src === path)) slide.items.unshift(hymnPictureItem(path))
        delete data.background
        moved.push(backgroundId)
    }

    Object.values(show.layouts).forEach((layout: any) => {
        ;(layout?.slides || []).forEach((ref: any) => {
            move(ref.id, ref)
            Object.entries(ref.children || {}).forEach(([childId, childData]) => move(childId, childData))
        })
    })
    if (!moved.length) return show

    // drop media entries nothing uses any more
    const stillUsed = new Set<string>()
    Object.values(show.layouts).forEach((layout: any) =>
        (layout?.slides || []).forEach((ref: any) => {
            if (ref.background) stillUsed.add(ref.background)
            Object.values(ref.children || {}).forEach((c: any) => c?.background && stillUsed.add(c.background))
        })
    )
    moved.forEach((id) => {
        if (!stillUsed.has(id)) delete show.media[id]
    })
    return show
}
