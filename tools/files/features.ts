// ----- Ijosin -----
// Slow PC mode and hymn pack sharing

import { get, writable } from "svelte/store"
import type { Project } from "../../types/Projects"
import { exportProject } from "../components/export/project"
import { activePage, activePopup, activeShow, categories, selected, shows, special } from "../stores"
import { _show } from "../components/helpers/shows"
import { newToast } from "../utils/common"
import { checkOptimizedMode } from "../utils/startup"
import { translateText } from "../utils/language"

// Slow PC mode: fewer animations and lighter thumbnails in the control window
export function setSlowPcMode(enabled: boolean) {
    special.update((a) => {
        if (enabled) a.optimizedMode = true
        else delete a.optimizedMode
        return a
    })
    checkOptimizedMode()
}

// Hymn pack: every song in the chosen categories saved as one file to share by flash drive or WhatsApp.
// The other church opens it from Import > Open a hymn pack.
export async function shareHymnPack(categoryIds: string[]) {
    const allShows = get(shows)
    const showIds = Object.entries(allShows)
        .filter(([_id, show]) => show && !show.private && categoryIds.includes(show.category || ""))
        .map(([id]) => id)

    if (!showIds.length) {
        newToast("There are no songs in this category to share yet.")
        return
    }

    const names = categoryIds.map((id) => translateText(get(categories)[id]?.name || id)).join(", ")
    const project: Project = {
        name: "Hymn pack - " + names,
        created: Date.now(),
        parent: "/",
        shows: showIds.map((id) => ({ id, type: "show" }))
    }

    await exportProject(project, "")
    newToast(`Hymn pack saved with ${showIds.length} songs.`)
}

// ----- Update notice -----
// When the computer is online, Ijosin reads one small file on justiceelliseyo.com that names the newest build.
// It sends nothing about the church. If a newer build exists, a notice offers the download page.
export const IJOSIN_BUILD = 7 // raise by one for every new installer, and match it in ijosin-latest.php on the site
const UPDATE_URL = "https://justiceelliseyo.com/ijosin-latest.php"
const SITE = "https://justiceelliseyo.com/"
export const ijosinUpdate = writable<{ build: number; version: string; notes: string; url: string } | null>(null)

export async function checkForIjosinUpdate(tries = 0) {
    if (typeof navigator !== "undefined" && !navigator.onLine) return
    try {
        const controller = new AbortController()
        const timer = setTimeout(() => controller.abort(), 8000)
        const res = await fetch(UPDATE_URL, { cache: "no-store", credentials: "omit", referrerPolicy: "no-referrer", signal: controller.signal })
        clearTimeout(timer)
        if (!res.ok) return
        const data = await res.json()
        const build = Number(data?.build)
        if (!Number.isFinite(build) || build <= IJOSIN_BUILD) return
        if (localStorage.getItem("ijosin_skip_build") === String(build)) return
        const url = typeof data.download === "string" && data.download.startsWith(SITE) ? data.download : SITE + "ijosin.html"
        ijosinUpdate.set({ build, version: String(data.version || "").slice(0, 20), notes: String(data.notes || "").slice(0, 300), url })
        // wait for any other popup to close first
        if (get(activePopup) !== null) {
            if (tries < 20) setTimeout(() => checkForIjosinUpdate(tries + 1), 60000)
            return
        }
        activePopup.set("ijosin_update")
    } catch {
        // offline or the site could not be reached: try again next start
    }
}

export function skipIjosinUpdate(build: number) {
    localStorage.setItem("ijosin_skip_build", String(build))
}

// ----- Close the song with Ctrl+A then Backspace -----
// When every slide of the open song is selected, Backspace (or Delete) closes the song instead of
// removing all its slides. The song keeps its slides and stays in the Shows list.
export function closeSongIfAllSlidesSelected(): boolean {
    const sel = get(selected)
    const show = get(activeShow)
    if (sel?.id !== "slide" || !show?.id || (show.type && show.type !== "show") || get(activePage) !== "show") return false
    const slides = _show(show.id).layouts("active").ref()[0] || []
    if (!slides.length || (sel.data?.length || 0) < slides.length) return false
    selected.set({ id: null, data: [] })
    activeShow.set(null)
    return true
}
