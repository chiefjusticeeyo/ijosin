// ----- Ijosin -----
// Slow PC mode and hymn pack sharing

import { get } from "svelte/store"
import type { Project } from "../../types/Projects"
import { exportProject } from "../components/export/project"
import { categories, shows, special } from "../stores"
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
