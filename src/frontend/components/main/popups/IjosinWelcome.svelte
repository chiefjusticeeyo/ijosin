<script lang="ts">
    // ----- Ijosin -----
    // Welcome and switch guide: shown after first setup, and from Import > Open the welcome guide
    import { Main } from "../../../../types/IPC/Main"
    import { sendMain } from "../../../IPC/main"
    import { activePopup, alertMessage, drawerTabsData, guideActive, scriptures, special } from "../../../stores"
    import { markSocImport } from "../../../ijosin/songbook"
    import { setSlowPcMode } from "../../../ijosin/features"
    import Icon from "../../helpers/Icon.svelte"
    import HRule from "../../input/HRule.svelte"
    import MaterialButton from "../../inputs/MaterialButton.svelte"
    import MaterialDropdown from "../../inputs/MaterialDropdown.svelte"
    import MaterialToggleSwitch from "../../inputs/MaterialToggleSwitch.svelte"

    const easyWorshipHelp =
        "Choose the <b>SongWords.db</b> (or SongsWords.db) file from EasyWorship's Data folder.<br>Select <b>Songs.db</b> at the same time to also bring the titles.<br><br>It is usually in:<br><i>Documents/Softouch/EasyWorship/Default/v6.1/Databases/Data/</i>"

    function importEasyWorship() {
        sendMain(Main.IMPORT, { channel: "easyworship", format: { name: "EasyWorship", extensions: ["db"], id: "easyworship" } })
        alertMessage.set(easyWorshipHelp)
        activePopup.set("alert")
    }
    function importVideoPsalm() {
        sendMain(Main.IMPORT, { channel: "videopsalm", format: { name: "VideoPsalm", extensions: ["json", "vpc"], id: "videopsalm" } })
        activePopup.set(null)
    }
    function importSocFolder() {
        markSocImport(120)
        sendMain(Main.IMPORT, { channel: "soc_folder", format: { name: "SOC folder", extensions: [] } })
        activePopup.set(null)
    }
    function importSocPdf() {
        markSocImport()
        sendMain(Main.IMPORT, { channel: "pdf", format: { name: "PDF", extensions: ["pdf"] } })
        activePopup.set(null)
    }
    function importSocPowerPoint() {
        markSocImport(120)
        sendMain(Main.IMPORT, { channel: "soc_powerpoint", format: { name: "PowerPoint", extensions: ["ppt", "pptx", "pptm"] } })
        activePopup.set(null)
    }
    function openHymnPack() {
        sendMain(Main.IMPORT, { channel: "freeshow_project", format: { name: "Hymn pack", extensions: ["project", "shows", "json", "zip"], id: "freeshow_project" } })
        activePopup.set(null)
    }

    $: bibleOptions = Object.entries($scriptures)
        .filter(([_id, a]: any) => !a.collection && !a.api)
        .map(([id, a]: any) => ({ value: id, label: a.customName || a.name }))
    $: mainBible = $drawerTabsData.scripture?.activeSubTab || bibleOptions[0]?.value || ""
    function setMainBible(e: any) {
        drawerTabsData.update((a) => {
            a.scripture = { ...(a.scripture || {}), activeSubTab: e.detail }
            return a
        })
    }

    function done() {
        if (!$drawerTabsData.scripture?.activeSubTab && mainBible) setMainBible({ detail: mainBible })
        special.update((a) => {
            a.ijosinWelcomeSeen = true
            return a
        })
        activePopup.set(null)
        guideActive.set(true)
    }
</script>

<div class="main">
    <p>Ijosin Deck is ready, with 24 hymns, service slides and 9 Bibles that work without internet. These steps bring in what your church already uses. You can skip any of them and come back later from <b>Import</b>.</p>

    <HRule title="1. Bring your songs from EasyWorship" />
    <div class="row">
        <MaterialButton variant="outlined" style="flex: 1;" on:click={importEasyWorship}>
            <img style="height: 40px;width: 48px;" src="./import-logos/easyworship.webp" alt="EasyWorship" draggable={false} />
            <p>EasyWorship songs</p>
        </MaterialButton>
        <MaterialButton variant="outlined" style="flex: 1;" on:click={importVideoPsalm}>
            <img style="height: 40px;width: 48px;" src="./import-logos/videopsalm.webp" alt="VideoPsalm" draggable={false} />
            <p>VideoPsalm songs</p>
        </MaterialButton>
    </div>

    <HRule title="2. Add your Songs of the Church (SOC) files" />
    <p class="small">Start each file name with its hymn number, like "45 Amazing Grace.pdf", then search 45 to find it.</p>
    <MaterialButton variant="outlined" style="justify-content: start;width: 100%;min-height: 50px;margin-bottom: 5px;" on:click={importSocFolder}>
        <Icon id="folder" size={1.8} white />
        <p>Choose your SOC folder <span style="opacity: 0.6;font-weight: normal;">(brings in every PDF and PowerPoint inside it)</span></p>
    </MaterialButton>
    <div class="row">
        <MaterialButton variant="outlined" style="flex: 1;" on:click={importSocPdf}>
            <img style="height: 40px;width: 48px;" src="./import-logos/pdf.webp" alt="PDF" draggable={false} />
            <p>SOC PDF files</p>
        </MaterialButton>
        <MaterialButton variant="outlined" style="flex: 1;" on:click={importSocPowerPoint}>
            <img style="height: 40px;width: 48px;" src="./import-logos/powerpoint.webp" alt="PowerPoint" draggable={false} />
            <p>SOC PowerPoint files</p>
        </MaterialButton>
    </div>

    <HRule title="3. Choose your main Bible" />
    <MaterialDropdown label="Main Bible" value={mainBible} options={bibleOptions} on:change={setMainBible} />

    <HRule title="4. Older or slower computer?" />
    <MaterialToggleSwitch label="Slow PC mode (fewer animations and effects)" checked={!!$special.optimizedMode} defaultValue={false} on:change={(e) => setSlowPcMode(e.detail)} />

    <HRule title="5. Got a hymn pack from another church?" />
    <MaterialButton variant="outlined" on:click={openHymnPack}>
        <Icon id="import" size={1.3} white />
        <p>Open a hymn pack</p>
    </MaterialButton>

    <MaterialButton variant="outlined" style="font-size: 1.4em;padding: 12px;margin-top: 20px;" on:click={done} white>
        <Icon id="check" size={2} />
        <p>Start using Ijosin Deck</p>
    </MaterialButton>
</div>

<style>
    .main {
        display: flex;
        flex-direction: column;
        gap: 6px;
        width: 55vw;
        max-width: 760px;
    }
    .row {
        display: flex;
        gap: 6px;
    }
    .row p,
    .main :global(button p) {
        margin-inline-start: 8px;
    }
    .main p {
        white-space: normal;
        overflow: visible;
    }
    .small {
        opacity: 0.7;
        font-size: 0.9em;
    }
</style>
