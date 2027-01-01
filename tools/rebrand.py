"""Apply the Ijosin rebrand to a clean FreeShow checkout.
Usage: python3 -I rebrand.py <freeshow_dir> <brand_dir> <bibles_dir>
Each edit asserts that its target text exists, so an upstream change fails loudly."""
import json, os, re, shutil, sys

root, brand, bibles = (os.path.abspath(p) for p in sys.argv[1:4])
NAME = "Ijosin"
CREDIT = "Created by Justice Ellis Eyo"
SITE = "https://justiceelliseyo.com/ijosin-deck"
CONTACT = "https://justiceelliseyo.com/contact"

def edit(rel, old, new, count=1):
    p = os.path.join(root, rel)
    s = open(p, encoding="utf-8").read()
    if old not in s:
        sys.exit(f"NOT FOUND in {rel}: {old[:70]!r}")
    s = s.replace(old, new) if count == 0 else s.replace(old, new, count)
    open(p, "w", encoding="utf-8").write(s)

# 1. package metadata
p = os.path.join(root, "package.json")
pkg = json.load(open(p, encoding="utf-8"))
pkg["name"] = "ijosin"
pkg["productName"] = NAME
pkg["description"] = "Free, offline worship presentation for churches. Based on FreeShow."
pkg["author"] = "Justice Ellis Eyo"
pkg["homepage"] = SITE
pkg.pop("repository", None)
json.dump(pkg, open(p, "w", encoding="utf-8"), indent=4, ensure_ascii=False)

# 2. installer config
y = "config/building/electron-builder.yaml"
edit(y, "appId: app.freeshow", "appId: com.justiceelliseyo.ijosin")
edit(y, "productName: FreeShow", f"productName: {NAME}")
edit(y, "artifactName: FreeShow-${version}-${arch}.${ext}", "artifactName: Ijosin-Setup-${version}-${arch}.${ext}")
p = os.path.join(root, y); s = open(p, encoding="utf-8").read()
s = re.sub(r"    azureSignOptions:\n(        .*\n)+", "", s)
s = s.replace("extraResources:\n", "extraResources:\n    - from: bibles/\n      to: bibles\n      filter:\n          - \"*.fsb\"\n          - \"*.txt\"\n", 1)
s += "\nnsis:\n    oneClick: false\n    allowToChangeInstallationDirectory: true\n    createDesktopShortcut: always\n    shortcutName: Ijosin\n"
open(p, "w", encoding="utf-8").write(s)

# 3. no error reporting to FreeShow's servers
edit("src/frontend/main.ts", "if (import.meta.env.PROD) {\n    Sentry.init(", "if (false) {\n    Sentry.init(")
edit("src/electron/IPC/responsesMain.ts", '    if (config.get("autoErrorReporting") === false) return', "    return // Ijosin: error reporting off")

# 3b. no usage analytics and no online verse-of-the-day request
edit("src/frontend/utils/analytics.ts", "function trackEvent(eventName: string, params?: Record<string, any>) {\n    if (get(isDev)) return\n",
     "function trackEvent(eventName: string, params?: Record<string, any>) {\n    return // Ijosin: no usage analytics\n    if (get(isDev)) return\n")
edit("src/frontend/components/main/votd.ts", "async function fetchData(): Promise<{ text: string; reference: string } | null> {\n",
     "async function fetchData(): Promise<{ text: string; reference: string } | null> {\n    return null // Ijosin: works offline, no online verse of the day\n")

# 4. no online update checks (they would point to FreeShow)
edit("src/electron/utils/updater.ts", "    if (!isProd) return", "    if (!isProd || true) return // Ijosin: offline, no auto-update")
edit("src/frontend/utils/checkForUpdates.ts", "    if (get(isDev) || get(alertUpdates) === false) return", "    return // Ijosin: offline, no update check")

# 5. own data folder, so it never mixes with an installed FreeShow
edit("src/electron/utils/files.ts", 'const appFolderName = "FreeShow"', f'const appFolderName = "{NAME}"')
edit("src/electron/data/store.ts", 'path.join(downloadsPath, "FreeShow")', f'path.join(downloadsPath, "{NAME}")')

# 6. bundled offline Bibles: fall back to the copies shipped with the app
edit("src/electron/IPC/responsesMain.ts",
     "    bible = loadFile(filePath, msg.id)\n\n    // convert",
     "    bible = loadFile(filePath, msg.id)\n\n    // Ijosin: Bibles shipped with the app\n    if (bible.error) bible = loadFile(path.join(process.resourcesPath || \"\", \"bibles\", msg.name + \".fsb\"), msg.id)\n\n    // convert")
index = json.load(open(os.path.join(bibles, "index.json"), encoding="utf-8"))
entries = ",\n".join(f'        "{b["id"]}": {{ name: {json.dumps(b["name"])}, id: "{b["id"]}" }}' for b in index)
p = os.path.join(root, "src/electron/data/defaults.ts"); s = open(p, encoding="utf-8").read()
s, n = re.subn(r"    scriptures: \{\n.*?\n    \},\n    scriptureSettings", "    scriptures: {\n" + entries + "\n    },\n    scriptureSettings", s, count=1, flags=re.S)
assert n == 1, "scriptures block"
s, n = re.subn(r"    playerVideos: \{\n.*?\n    \},\n", "    playerVideos: {},\n", s, count=1, flags=re.S)
assert n == 1, "playerVideos block"
s = s.replace('color: "#F0008C"', 'color: "#a8324a"', 1)
open(p, "w", encoding="utf-8").write(s)

# 7. brand colours: charcoal UI (site #222222), burgundy accent from #5C1A24 lightened for readability
t = "src/frontend/components/settings/tabs/defaultThemes.ts"
edit(t, '''            primary: "#242832",
            "primary-lighter": "#2f3542",
            "primary-darker": "#191923",
            "primary-darkest": "#12121c",
            text: "#f0f0ff",
            textInvert: "#131313",
            "secondary-text": "#f0f0ff",
            secondary: "#F0008C",
            "secondary-opacity": "rgba(240, 0, 140, 0.5)",''', '''            primary: "#222222",
            "primary-lighter": "#2e2e2e",
            "primary-darker": "#1a1a1a",
            "primary-darkest": "#121212",
            text: "#fdfdfc",
            textInvert: "#131313",
            "secondary-text": "#ffffff",
            secondary: "#a8324a",
            "secondary-opacity": "rgba(168, 50, 74, 0.5)",''')

# 8. visible names
for rel in ["src/frontend/components/main/Top.svelte", "src/frontend/components/main/Splash.svelte", "src/frontend/components/main/ProfileSelector.svelte"]:
    edit(rel, ">FreeShow</h1>", f">{NAME}</h1>")
edit("public/index.html", "<title>FreeShow</title>", f"<title>{NAME}</title>")
edit("public/loading.html", "<title>FreeShow - Loading</title>", f"<title>{NAME} - Loading</title>")
edit("src/electron/ndi/NdiSender.ts", "`FreeShow NDI", f"`{NAME} NDI")
edit("src/electron/omt/OmtSender.ts", "`FreeShow OMT", f"`{NAME} OMT")
edit("src/frontend/utils/createData.ts", 'value: "FreeShow", style: "font-size:50px;font-weight:bold;color:#F0008C;"', f'value: "{NAME}", style: "font-size:50px;font-weight:bold;color:#a8324a;"')
p = os.path.join(root, "public/lang/en.json"); s = open(p, encoding="utf-8").read()
s = s.replace('"Welcome to FreeShow"', f'"Welcome to {NAME}"')
open(p, "w", encoding="utf-8").write(s)

# 9. About screen: credit, support links, and the required FreeShow credit
a = "src/frontend/components/main/popups/About.svelte"
edit(a, '''        <img style="height: 35px;" src="./import-logos/freeshow.webp" alt="FreeShow-logo" draggable={false} />
        <h1 style="color: var(--text);font-size: 1.7em;">FreeShow</h1>''', f'''        <img style="height: 35px;" src="./ijosin-logo.png" alt="{NAME} logo" draggable={{false}} />
        <h1 style="color: var(--text);font-size: 1.7em;">{NAME}</h1>''')
p = os.path.join(root, a); s = open(p, encoding="utf-8").read()
s, n = re.subn(r'        <MaterialButton variant="outlined".*?</MaterialButton>\n', "", s, count=1, flags=re.S)
assert n == 1, "update button"
s, n = re.subn(r'    <div class="text">\n.*?\n    </div>\n\n    <hr />', f'''    <div class="text">
        <div>{CREDIT}.</div>
        <div>• Download, guides and updates: <Link url="{SITE}">justiceelliseyo.com/ijosin</Link></div>
        <div>• Questions or problems: <Link url="{CONTACT}">contact form</Link> (choose Ijosin)</div>
        <div style="margin-top: 8px;opacity: 0.8;">• Based on <Link url="https://freeshow.app/">FreeShow</Link> by ChurchApps, free software under the GNU GPL v3. Ijosin is also free software under the same licence.</div>
        <div style="opacity: 0.8;">• Yoruba, Igbo and Hausa Bibles: Biblica® Open Contemporary Bibles, CC BY-SA 4.0, from eBible.org. English Bibles are public domain.</div>
    </div>

    <hr />''', s, count=1, flags=re.S)
assert n == 1, "about text"
open(p, "w", encoding="utf-8").write(s)

# 10. icons and Bibles
pub = os.path.join(root, "public")
shutil.copy(os.path.join(brand, "logo.png"), os.path.join(pub, "icon.png"))
shutil.copy(os.path.join(brand, "logo.png"), os.path.join(pub, "512x512.png"))
shutil.copy(os.path.join(brand, "logo.png"), os.path.join(pub, "ijosin-logo.png"))
shutil.copy(os.path.join(brand, "icon.ico"), os.path.join(pub, "icon.ico"))
dst = os.path.join(root, "bibles"); os.makedirs(dst, exist_ok=True)
for f in os.listdir(bibles):
    if f.endswith((".fsb", ".txt")): shutil.copy(os.path.join(bibles, f), dst)

# 11. starter hymns: copied into the shows folder on first run (marker file stops repeats)
edit("src/electron/utils/files.ts",
     "export async function loadShowsAsync(returnShows = false, reCacheNames: string[] = []) {\n    const showsPath = getDataFolderPath(\"shows\")\n",
     "export async function loadShowsAsync(returnShows = false, reCacheNames: string[] = []) {\n    const showsPath = getDataFolderPath(\"shows\")\n    seedStarterHymns(showsPath)\n")
p = os.path.join(root, "src/electron/utils/files.ts"); s = open(p, encoding="utf-8").read()
s += """

// Ijosin: copy the starter hymns and service slides shipped with the app into the shows folder, once each
function seedStarterHymns(showsPath: string) {
    const bundles = [
        { folder: "starter-hymns", marker: ".ijosin-starter-hymns" },
        { folder: "service-templates", marker: ".ijosin-service-templates" }
    ]
    for (const bundle of bundles) {
        try {
            const marker = path.join(showsPath, bundle.marker)
            if (fs.existsSync(marker)) continue
            const source = path.join(process.resourcesPath || "", bundle.folder)
            if (!fs.existsSync(source)) continue
            if (!fs.existsSync(showsPath)) fs.mkdirSync(showsPath, { recursive: true })
            for (const file of fs.readdirSync(source)) {
                if (!file.endsWith(".show")) continue
                const target = path.join(showsPath, file)
                if (!fs.existsSync(target)) fs.copyFileSync(path.join(source, file), target)
            }
            fs.writeFileSync(marker, "Added by Ijosin. Delete this file to add them again.")
        } catch (err) {
            console.error("Could not add " + bundle.folder + ":", err)
        }
    }
}
"""
open(p, "w", encoding="utf-8").write(s)
y = os.path.join(root, "config/building/electron-builder.yaml"); s = open(y, encoding="utf-8").read()
s = s.replace("extraResources:\n", "extraResources:\n    - from: starter-hymns/\n      to: starter-hymns\n      filter:\n          - \"*.show\"\n    - from: service-templates/\n      to: service-templates\n      filter:\n          - \"*.show\"\n", 1)
open(y, "w", encoding="utf-8").write(s)

# 12. save every 2 minutes by default (power cuts)
edit("src/electron/data/defaults.ts", 'autosave: "15min",', 'autosave: "2min",')

# 13. Songs of the Church: number call-up for imported SOC PowerPoint/PDF files, and a link to get files
os.makedirs(os.path.join(root, "src/frontend/ijosin"), exist_ok=True)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "files", "songbook.ts"), os.path.join(root, "src/frontend/ijosin/songbook.ts"))
edit("src/frontend/converters/imageShow.ts", "    show.name = checkName(name, showId)\n",
     "    show.name = checkName(name, showId)\n    applySongbookNumber(show, name)\n")
p = os.path.join(root, "src/frontend/converters/imageShow.ts"); s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write('import { applySongbookNumber } from "../ijosin/songbook"\n' + s)
ppt = "src/frontend/converters/powerpoint/powerpointImporter.ts"
edit(ppt, '            show.origin = "powerpoint"\n', '            show.origin = "powerpoint"\n            applySongbookNumber(show, name)\n')
edit(ppt, '                show.meta = {\n                    title: meta["dc:title"] || show.name,',
     '                show.meta = {\n                    ...show.meta,\n                    title: show.meta?.title || meta["dc:title"] || show.name,')
p = os.path.join(root, ppt); s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write('import { applySongbookNumber } from "../../ijosin/songbook"\n' + s)
imp = "src/frontend/components/main/popups/Import.svelte"
edit(imp, '    import { presentationExtensions } from "../../../values/extensions"\n',
     '    import { presentationExtensions } from "../../../values/extensions"\n    import { SOC_DOWNLOAD_PAGE, markSocImport } from "../../../ijosin/songbook"\n')
soc_block = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "files", "import-soc.svelte"), encoding="utf-8").read()
edit(imp, '{:else}\n    <div style="display: flex;gap: 5px;">\n        {#each freeshow_primary_formats as format}',
     '{:else}\n' + soc_block + '    <div style="display: flex;gap: 5px;">\n        {#each freeshow_primary_formats as format}')

# 14. Next release features: welcome guide, slow PC mode, hymn pack sharing, search box
FILES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "files")
shutil.copy(os.path.join(FILES, "features.ts"), os.path.join(root, "src/frontend/ijosin/features.ts"))
shutil.copy(os.path.join(FILES, "IjosinWelcome.svelte"), os.path.join(root, "src/frontend/components/main/popups/IjosinWelcome.svelte"))
edit("src/frontend/utils/popup.ts", 'import Initialize from "../components/main/popups/Initialize.svelte"\n',
     'import Initialize from "../components/main/popups/Initialize.svelte"\nimport IjosinWelcome from "../components/main/popups/IjosinWelcome.svelte"\n')
edit("src/frontend/utils/popup.ts", "    initialize: Initialize,\n", "    initialize: Initialize,\n    ijosin_welcome: IjosinWelcome,\n")
edit("src/types/Main.ts", '    | "initialize"\n', '    | "initialize"\n    | "ijosin_welcome"\n')
edit("public/lang/en.json", f'"initialize": "Welcome to {NAME}",', f'"initialize": "Welcome to {NAME}",\n        "ijosin_welcome": "Bring in your church\'s songs and Bible",')
# after first setup, open the welcome guide (the guided tour starts when it is closed)
edit("src/frontend/components/main/popups/Initialize.svelte", "        guideActive.set(true)\n        activePopup.set(null)\n", '        activePopup.set("ijosin_welcome")\n')
# slow PC mode: body class for the control window only
edit("src/frontend/utils/startup.ts", "    isOptimizedMode.set(shouldBeEnabled)\n",
     '    isOptimizedMode.set(shouldBeEnabled)\n    if (typeof document !== "undefined" && !get(currentWindow)) document.body.classList.toggle("ijosin-slow-pc", !!shouldBeEnabled)\n')
p = os.path.join(root, "public/global.css"); s = open(p, encoding="utf-8").read()
s += "\n/* Ijosin: slow PC mode turns off animations in the control window */\nbody.ijosin-slow-pc *,\nbody.ijosin-slow-pc *::before,\nbody.ijosin-slow-pc *::after {\n    transition: none !important;\n    animation: none !important;\n    box-shadow: none !important;\n}\n"
open(p, "w", encoding="utf-8").write(s)
# settings: slow PC switch; no update check or error reporting (both are off in Ijosin)
o = "src/frontend/components/settings/tabs/Other.svelte"
edit(o, '<!-- <MaterialToggleSwitch label="settings.optimized_mode" checked={$special.optimizedMode} defaultValue={false} on:change={(e) => updateSpecial(e.detail, "optimizedMode")} /> -->',
     '<MaterialToggleSwitch label="Slow PC mode (fewer animations and effects)" checked={!!$special.optimizedMode} defaultValue={false} on:change={(e) => setSlowPcMode(e.detail)} />')
edit(o, '    import MaterialToggleSwitch from "../../inputs/MaterialToggleSwitch.svelte"\n',
     '    import MaterialToggleSwitch from "../../inputs/MaterialToggleSwitch.svelte"\n    import { setSlowPcMode } from "../../../ijosin/features"\n')
p = os.path.join(root, o); s = open(p, encoding="utf-8").read()
s, n = re.subn(r'<MaterialButton variant="outlined" style="width: 100%;margin-bottom: 20px;" icon="loop" on:click=\{\(\) => activePopup.set\("update_manager"\)\}>.*?</MaterialButton>\n', "", s, count=1, flags=re.S)
assert n == 1, "update button in settings"
s, n = re.subn(r'<MaterialToggleSwitch label="settings.auto_error_reporting".*?/>\n', "", s, count=1)
assert n == 1, "error reporting toggle"
open(p, "w", encoding="utf-8").write(s)
# hymn pack: right-click a song category > Share as hymn pack
cm = "src/frontend/components/context/contextMenus.ts"
edit(cm, '    use_as_archive: { label: "context.use_as_archive", icon: "archive" },\n',
     '    use_as_archive: { label: "context.use_as_archive", icon: "archive" },\n    share_hymn_pack: { label: "Share as hymn pack", icon: "export" },\n')
edit(cm, '"metadata_display", "SEPARATOR", "delete", "SEPARATOR", "use_as_archive"],', '"metadata_display", "SEPARATOR", "share_hymn_pack", "SEPARATOR", "delete", "SEPARATOR", "use_as_archive"],')
mc = "src/frontend/components/context/menuClick.ts"
edit(mc, "    use_as_archive: (obj: ObjData) => {\n",
     '    share_hymn_pack: (obj: ObjData) => {\n        if (obj.sel?.id !== "category_shows" || !obj.sel.data?.length) return\n        shareHymnPack(obj.sel.data)\n    },\n    use_as_archive: (obj: ObjData) => {\n')
p = os.path.join(root, mc); s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write('import { shareHymnPack } from "../../ijosin/features"\n' + s)
# always-visible search box in the top bar (opens Quick search)
tp = "src/frontend/components/main/Top.svelte"
edit(tp, "    import { activeEdit, activePage,", "    import { quickSearchActive } from \"../../stores\"\n    import { activeEdit, activePage,")
edit(tp, '    <span style="width: var(--navigation-width);justify-content: flex-end;">\n',
     '    <span style="width: var(--navigation-width);justify-content: flex-end;">\n' + open(os.path.join(FILES, "search-box.svelte"), encoding="utf-8").read())
p = os.path.join(root, tp); s = open(p, encoding="utf-8").read()
i = s.rindex("</style>")
s = s[:i] + open(os.path.join(FILES, "search-box.css"), encoding="utf-8").read() + s[i:]
open(p, "w", encoding="utf-8").write(s)
# service slides into the shows list

# 15. Bible verses in the search box (Quick search): turn on the reference search, falling back to the first Bible
qs = "src/frontend/components/quicksearch/quicksearch.ts"
edit(qs, 'import { getMediaResults, showResult } from "./quicksearchData"', 'import { getBibleResults, getMediaResults, showResult } from "./quicksearchData"')
edit(qs, '''    // if (isVisible("bible")) {
    //     const bibleResults = trimValues(await getBibleResults(searchValue), MAX_RESULTS_LARGE)
    //     addValues(bibleResults, "bible", "bible")
    // }''', '''    if (isVisible("bible") && /\\d/.test(rawSearchValue)) {
        const bibleResults = trimValues(await getBibleResults(rawSearchValue.trim()), MAX_RESULTS_LARGE)
        addValues(bibleResults, "bible", "bible")
    }''')
qd = "src/frontend/components/quicksearch/quicksearchData.ts"
edit(qd, "    const activeBibleId = get(drawerTabsData).scripture?.activeSubTab\n",
     "    const activeBibleId = get(drawerTabsData).scripture?.activeSubTab || Object.keys(get(scriptures)).find((id) => !get(scriptures)[id]?.api && !get(scriptures)[id]?.collection)\n")
edit(qd, "    const bookResult = bibleData.bookSearch(searchValue)\n",
     """    const bookResult: any = bibleData.bookSearch(searchValue)
    // Ijosin: read chapter and verses like "John 3:16", "Johanu 3:16-18" or "Psalm 23" from the typed text
    if (bookResult?.book) {
        const cv = searchValue.match(/(\\d+)\\s*[:.]\\s*(\\d+)(?:\\s*-\\s*(\\d+))?\\s*$/)
        const chapterOnly = searchValue.match(/\\s(\\d+)\\s*$/)
        if (cv) {
            const start = Number(cv[2])
            const end = cv[3] ? Number(cv[3]) : start
            bookResult.chapter = Number(cv[1])
            bookResult.verses = end >= start ? Array.from({ length: Math.min(end - start + 1, 200) }, (_, i) => start + i) : [start]
        } else if (chapterOnly) {
            bookResult.chapter = Number(chapterOnly[1])
            bookResult.verses = []
        }
    }
""")
edit(qd, "                play: !!bookResult.chapter // Auto-play if specific chapter/verse is found? Or maybe just open", "                play: false // Ijosin: open the verse ready to show, never straight to the screen")

# 16. Brand accent everywhere: replace FreeShow pink/purple and the old burgundy with site gold (#C5A059),
#     and set the base colours of the main window and the phone/stage web apps to charcoal
import glob as _glob
GOLD_MAP = [
    ("#f0008c", "#C5A059"), ("#F0008C", "#C5A059"),
    ("rgba(240, 0, 140, 0.5)", "rgba(197, 160, 89, 0.5)"), ("rgb(240, 0, 140)", "rgb(197, 160, 89)"),
    ("#a8324a", "#C5A059"), ("rgba(168, 50, 74, 0.5)", "rgba(197, 160, 89, 0.5)"),
    ("#8000f0", "#8C6D33"), ("#9000f0", "#97773A"), ("#b300f0", "#A98742"), ("#d100db", "#B9954D"),
    ("#e800f0", "#D2B06C"), ("rgb(169, 0, 240)", "rgb(140, 109, 51)"),
]
_skip = {"src/frontend/components/settings/tabs/defaultThemes.ts"}
_n = 0
for _pat in ("src/**/*.svelte", "src/**/*.ts", "src/**/*.css", "public/*.css"):
    for _f in _glob.glob(os.path.join(root, _pat), recursive=True):
        _rel = os.path.relpath(_f, root)
        if _rel in _skip:
            continue
        _s = open(_f, encoding="utf-8").read()
        _o = _s
        for _a, _b in GOLD_MAP:
            _s = _s.replace(_a, _b)
        if _s != _o:
            open(_f, "w", encoding="utf-8").write(_s)
            _n += 1
assert _n >= 10, _n
# default theme: the remaining burgundy lines were already replaced above except in defaultThemes.ts
edit("src/frontend/components/settings/tabs/defaultThemes.ts", '''            secondary: "#a8324a",
            "secondary-opacity": "rgba(168, 50, 74, 0.5)",''', '''            secondary: "#C5A059",
            "secondary-opacity": "rgba(197, 160, 89, 0.5)",''')
BASE_VARS = [("--primary: #242832", "--primary: #222222"), ("--primary-lighter: #2f3542", "--primary-lighter: #2e2e2e"),
             ("--primary-darker: #191923", "--primary-darker: #1a1a1a"), ("--primary-darkest: #12121c", "--primary-darkest: #121212"),
             ("--text: #f0f0ff", "--text: #fdfdfc"), ("--transparent: #232530", "--transparent: #262626"), ("--accent: #90caf9", "--accent: #D9BC82")]
for _f in ["public/global.css"] + [os.path.relpath(p, root) for p in _glob.glob(os.path.join(root, "src/server/*/App.svelte"))]:
    _p = os.path.join(root, _f)
    _s = open(_p, encoding="utf-8").read()
    for _a, _b in BASE_VARS:
        _s = _s.replace(_a, _b)
    open(_p, "w", encoding="utf-8").write(_s)

# 17. Update notice: check justiceelliseyo.com for a newer build when online, offer the download page
shutil.copy(os.path.join(FILES, "IjosinUpdate.svelte"), os.path.join(root, "src/frontend/components/main/popups/IjosinUpdate.svelte"))
edit("src/frontend/utils/popup.ts", 'import IjosinWelcome from "../components/main/popups/IjosinWelcome.svelte"\n',
     'import IjosinWelcome from "../components/main/popups/IjosinWelcome.svelte"\nimport IjosinUpdate from "../components/main/popups/IjosinUpdate.svelte"\n')
edit("src/frontend/utils/popup.ts", "    ijosin_welcome: IjosinWelcome,\n", "    ijosin_welcome: IjosinWelcome,\n    ijosin_update: IjosinUpdate,\n")
edit("src/types/Main.ts", '    | "ijosin_welcome"\n', '    | "ijosin_welcome"\n    | "ijosin_update"\n')
edit("public/lang/en.json", '"ijosin_welcome": "Bring in your church\'s songs and Bible",', '"ijosin_welcome": "Bring in your church\'s songs and Bible",\n        "ijosin_update": "New version of Ijosin",')
edit("src/frontend/utils/startup.ts", "    setInterval(() => checkRamUsage(), 600000)\n}\n",
     '    setInterval(() => checkRamUsage(), 600000)\n\n    // Ijosin: update notice (reads one file on justiceelliseyo.com, sends nothing about the church)\n    setTimeout(() => import("../ijosin/features").then((m) => m.checkForIjosinUpdate()), 20000)\n}\n')

# 18. Dark text on gold buttons and toggles (gold is too light for white text)
edit("src/frontend/App.svelte", '    $: secondaryContrast = `--secondary-text: ${contrastColor === "#000000" ? "#131313" : "#f0f0ff"};`',
     '    // Ijosin: dark text on light accents such as gold (FreeShow switches only above 186)\n    $: secondaryLight = (() => { const h = ($themes[$theme]?.colors?.secondary || "").replace("#", ""); if (h.length !== 6) return false; const r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16); return r * 0.299 + g * 0.587 + b * 0.114 > 150 })()\n    $: secondaryContrast = `--secondary-text: ${contrastColor === "#000000" || secondaryLight ? "#131313" : "#f0f0ff"};`')

# 19. Ctrl+A then Backspace (or Delete) on the open song closes it, keeping all its slides
edit("src/frontend/utils/shortcuts.ts", '    Delete: () => (get(contextActive) ? null : deleteAction(get(selected), "remove")),',
     '    Delete: () => {\n        if (get(contextActive)) return\n        // Ijosin: all slides of the open song selected (Ctrl+A) closes the song instead of removing every slide\n        if (closeSongIfAllSlidesSelected()) return\n        deleteAction(get(selected), "remove")\n    },')
edit("src/frontend/utils/shortcuts.ts", 'import { copy, cut, deleteAction, duplicate, paste, selectAll } from "../components/helpers/clipboard"\n',
     'import { copy, cut, deleteAction, duplicate, paste, selectAll } from "../components/helpers/clipboard"\nimport { closeSongIfAllSlidesSelected } from "../ijosin/features"\n')

# 20. Donate bar: ask for gifts to Ijosin (Selar), not to FreeShow; shown now and then in any month
_tb = "src/frontend/components/main/Tipbar.svelte"
edit(_tb, 'donate: "FreeShow is free because of the generous gifts of our users. Would you consider donating to FreeShow? With your help we can continue to meet the tech needs of the Church."',
     'donate: "Ijosin is free for every church. Gifts keep it free and pay for new features. Would you consider giving?"')
edit(_tb, ' || new Date().getMonth() !== 11 || new Date().getFullYear() !== 2026', '')
edit(_tb, 'sendMain(Main.URL, "https://churchapps.org/partner#give")', 'sendMain(Main.URL, "https://selar.com/showlove/justiceelliseyo")')
edit(_tb, '<span style="font-weight: bold;color: white;">Donate</span>\n                    <Icon id="launch" white />', '<span style="font-weight: bold;color: #131313;">Give</span>\n                    <Icon id="launch" />')

# 21. Rename the app to Ijosin Deck (Ijosin is now the family name). Keep the old data folder so songs and settings carry over.
DECK = "Ijosin Deck"
p = os.path.join(root, "package.json")
pkg = json.load(open(p, encoding="utf-8"))
pkg["productName"] = DECK
pkg["description"] = "Ijosin Deck: free, offline worship presentation for churches. Based on FreeShow."
json.dump(pkg, open(p, "w", encoding="utf-8"), indent=4, ensure_ascii=False)
y = "config/building/electron-builder.yaml"
edit(y, f"productName: {NAME}", f"productName: {DECK}")
edit(y, "artifactName: Ijosin-Setup-${version}-${arch}.${ext}", "artifactName: Ijosin-Deck-Setup-${version}-${arch}.${ext}")
edit(y, "shortcutName: Ijosin\n", f"shortcutName: {DECK}\n")
open(os.path.join(root, "src/electron/ijosinPaths.ts"), "w", encoding="utf-8").write(
    '// ----- Ijosin -----\n'
    '// The app is called Ijosin Deck, but its settings stay in the "Ijosin" folder used before the rename,\n'
    '// so churches keep their settings when they update. Imported first in index.ts.\n'
    'import { app } from "electron"\nimport path from "path"\n\n'
    'app.setPath("userData", path.join(app.getPath("appData"), "Ijosin"))\n')
edit("src/electron/index.ts", '// This is the electron entry point\n\n', '// This is the electron entry point\n\nimport "./ijosinPaths"\n')
for f in ("src/frontend/components/main/Top.svelte", "src/frontend/components/main/ProfileSelector.svelte", "src/frontend/components/main/Splash.svelte"):
    edit(f, ">Ijosin</h1>", f">{DECK}</h1>")
ab = "src/frontend/components/main/popups/About.svelte"
edit(ab, f'alt="{NAME} logo"', f'alt="{DECK} logo"')
edit(ab, f'font-size: 1.7em;">{NAME}</h1>', f'font-size: 1.7em;">{DECK}</h1>')
edit(ab, "(choose Ijosin)", "(choose Ijosin Deck enquiry)")
edit(ab, "Ijosin is also free software under the same licence.", "Ijosin Deck is also free software under the same licence.")
edit("public/index.html", "<title>Ijosin</title>", f"<title>{DECK}</title>")
edit("public/loading.html", "<title>Ijosin - Loading</title>", f"<title>{DECK} - Loading</title>")
edit("public/lang/en.json", '"initialize": "Welcome to Ijosin",', f'"initialize": "Welcome to {DECK}",')
edit("public/lang/en.json", '"ijosin_update": "New version of Ijosin",', f'"ijosin_update": "New version of {DECK}",')
edit("src/frontend/components/main/Tipbar.svelte", 'donate: "Ijosin is free for every church.', f'donate: "{DECK} is free for every church.')
w = "src/frontend/components/main/popups/IjosinWelcome.svelte"
edit(w, "<p>Ijosin is ready,", f"<p>{DECK} is ready,")
edit(w, "<p>Start using Ijosin</p>", f"<p>Start using {DECK}</p>")
edit("src/frontend/components/main/popups/IjosinUpdate.svelte", "A new version of Ijosin{", f"A new version of {DECK}{{")

# 22. Black and gold gradients, used sparingly: brand name, top bar, active markers, gold buttons
GOLD_TEXT = "background: linear-gradient(135deg, #E9D3A0 0%, #C5A059 48%, #A98742 100%);-webkit-background-clip: text;background-clip: text;color: transparent;"
with open(os.path.join(root, "public/global.css"), "a", encoding="utf-8") as fh:
    fh.write("""
/* Ijosin Deck: black and gold gradients */
.ij-gold-text {
    background: linear-gradient(135deg, #e9d3a0 0%, #c5a059 48%, #a98742 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent !important;
}
""")
edit("src/frontend/components/main/Top.svelte", f'font-size: 1.8em;">{DECK}</h1>', f'font-size: 1.8em;" class="ij-gold-text">{DECK}</h1>')
edit("src/frontend/components/main/Top.svelte", """        box-shadow: 0 0 4px rgb(0 0 0 / 0.4);
""", """        box-shadow: 0 0 4px rgb(0 0 0 / 0.4);
        /* Ijosin: charcoal gradient with a gold line underneath */
        background: linear-gradient(180deg, #2c2c2c 0%, #1b1b1b 100%);
""")
edit("src/frontend/components/main/Top.svelte", """    .top span {
        display: flex;
    }
""", """    .top span {
        display: flex;
    }
    .top::after {
        content: "";
        position: absolute;
        left: 0;
        right: 0;
        bottom: 0;
        height: 1px;
        pointer-events: none;
        background: linear-gradient(90deg, transparent 0%, rgb(197 160 89 / 0.35) 15%, #c5a059 50%, rgb(197 160 89 / 0.35) 85%, transparent 100%);
    }
""")
edit("src/frontend/components/main/ProfileSelector.svelte", f"<h1>{DECK}</h1>", f'<h1 class="ij-gold-text">{DECK}</h1>')
sp = "src/frontend/components/main/Splash.svelte"
edit(sp, f"<h1>{DECK}</h1>", f'<h1 class="ij-gold-text">{DECK}</h1>\n    <div class="ij-rule" />')
edit(sp, """    p {
        overflow: initial;
    }
""", """    p {
        overflow: initial;
    }

    .ij-rule {
        width: 160px;
        height: 2px;
        margin: 6px 0 4px;
        border-radius: 2px;
        background: linear-gradient(90deg, transparent, #c5a059, transparent);
    }
    :global(.loader.\\#splash) {
        background: radial-gradient(ellipse at 50% 30%, rgb(197 160 89 / 0.07) 0%, transparent 60%);
    }
""")
edit("src/frontend/components/main/popups/About.svelte", f'<h1 style="color: var(--text);font-size: 1.7em;">{DECK}</h1>', f'<h1 style="font-size: 1.7em;" class="ij-gold-text">{DECK}</h1>')
mb = "src/frontend/components/inputs/MaterialButton.svelte"
edit(mb, "(gradient ? 'linear-gradient(160deg, #8C6D33 0%, #97773A 10%, #A98742 30%, #B9954D 50%, #C5A059 100%)' : 'var(--secondary)')",
     "'linear-gradient(160deg, color-mix(in srgb, var(--secondary) 86%, black) 0%, var(--secondary) 55%, color-mix(in srgb, var(--secondary) 78%, white) 100%)'")
edit(mb, """    .highlight.active {
        background-color: var(--secondary);
""", """    .highlight.active {
        background-color: var(--secondary);
        background-image: linear-gradient(90deg, color-mix(in srgb, var(--secondary) 70%, black), var(--secondary), color-mix(in srgb, var(--secondary) 70%, white));
""")
edit(mb, """        border-left: 4px solid var(--secondary) !important;
    }""", """        border-left: 4px solid var(--secondary) !important;
        border-image: linear-gradient(180deg, color-mix(in srgb, var(--secondary) 70%, white), var(--secondary), color-mix(in srgb, var(--secondary) 65%, black)) 1 !important;
    }""")

# 23. SOC: bring in a whole folder at once (every PDF and PowerPoint inside, folders within it too)
edit("src/frontend/ijosin/songbook.ts", """export function markSocImport() {
    socImportUntil = Date.now() + 10 * 60 * 1000
}""", """export function markSocImport(minutes = 10) {
    socImportUntil = Date.now() + minutes * 60 * 1000
}""")
rm = "src/electron/IPC/responsesMain.ts"
edit(rm, """export async function startImport(data: { channel: string; format: { name: string; extensions: string[] } }) {
""", """// Ijosin: every SOC PDF and PowerPoint in a folder, including folders inside it
function findSocFiles(folder: string, depth = 0): string[] {
    if (depth > 6) return []
    let found: string[] = []
    let entries: fs.Dirent[] = []
    try {
        entries = fs.readdirSync(folder, { withFileTypes: true })
    } catch {
        return []
    }
    for (const entry of entries) {
        if (entry.name.startsWith(".") || entry.name.startsWith("~$")) continue
        const full = path.join(folder, entry.name)
        if (entry.isDirectory()) found = found.concat(findSocFiles(full, depth + 1))
        else if (/\\.(pdf|pptx?|pptm)$/i.test(entry.name)) found.push(full)
    }
    return found
}

export async function startImport(data: { channel: string; format: { name: string; extensions: string[] } }) {
    if (data.channel === "soc_folder") {
        const folder = await selectFolderDialog()
        if (!folder) return
        const socFiles = findSocFiles(folder)
        const pdfs = socFiles.filter((a) => /\\.pdf$/i.test(a))
        const slides = socFiles.filter((a) => !/\\.pdf$/i.test(a))
        if (!socFiles.length) {
            sendToMain(ToMain.ALERT, "No PDF or PowerPoint files were found in that folder or the folders inside it.")
            return
        }
        if (pdfs.length) await importShow("pdf", pdfs)
        if (slides.length) await importShow("powerpoint", slides)
        return
    }

""")
edit(rm, "selectFiles, selectFilesDialog, selectFolder,", "selectFiles, selectFilesDialog, selectFolder, selectFolderDialog,")
FOLDER_BTN = """<MaterialButton variant="outlined" style="justify-content: start;width: 100%;min-height: 50px;margin-bottom: 5px;" on:click={importSocFolder}>
            <Icon id="folder" size={1.8} white />
            <p>Choose your SOC folder <span style="opacity: 0.6;font-weight: normal;">(brings in every PDF and PowerPoint inside it)</span></p>
        </MaterialButton>
        """
w = "src/frontend/components/main/popups/IjosinWelcome.svelte"
edit(w, """    function importSocPdf() {""", """    function importSocFolder() {
        markSocImport(120)
        sendMain(Main.IMPORT, { channel: "soc_folder", format: { name: "SOC folder", extensions: [] } })
        activePopup.set(null)
    }
    function importSocPdf() {""")
edit(w, """    <p class="small">Start each file name with its hymn number, like "45 Amazing Grace.pdf", then search 45 to find it.</p>
    <div class="row">""", """    <p class="small">Start each file name with its hymn number, like "45 Amazing Grace.pdf", then search 45 to find it.</p>
    """ + FOLDER_BTN.replace("\n        ", "\n    ") + """<div class="row">""")
imp = "src/frontend/components/main/popups/Import.svelte"
edit(imp, """    <div style="display: flex;gap: 5px;margin-bottom: 10px;">
        <MaterialButton
            variant="outlined"
            style="justify-content: start;flex: 1;min-height: 50px;font-weight: normal;"
            on:click={() => {
                markSocImport()""", """    """ + FOLDER_BTN.replace("{importSocFolder}", """{() => {
                markSocImport(120)
                sendMain(Main.IMPORT, { channel: "soc_folder", format: { name: "SOC folder", extensions: [] } })
                activePopup.set(null)
            }}""").replace("\n        ", "\n    ") + """<div style="display: flex;gap: 5px;margin-bottom: 10px;">
        <MaterialButton
            variant="outlined"
            style="justify-content: start;flex: 1;min-height: 50px;font-weight: normal;"
            on:click={() => {
                markSocImport()""")

# 24. SOC PowerPoint (.ppt/.pptx) files: turn each into a PDF with LibreOffice or PowerPoint on this computer,
#     then bring it in as picture slides (SOC slides are pictures of the sheet music), numbered from the file name
pp = "src/electron/output/ppt/pptToPdf.ts"
with open(os.path.join(root, pp), "a", encoding="utf-8") as fh:
    fh.write('''
// ----- Ijosin: many SOC presentations at once -----
type PdfJob = { src: string; dst: string }

async function libreOfficeBatch(jobs: PdfJob[], outputFolder: string): Promise<boolean> {
    try {
        await execFileAsync(getSofficePath(), ["--headless", "--convert-to", "pdf", "--outdir", outputFolder, ...jobs.map((j) => j.src)], { timeout: 15 * 60 * 1000 })
    } catch (err) {
        if ((err as NodeJS.ErrnoException)?.code === "ENOENT") return false
    }
    return jobs.some((j) => fs.existsSync(j.dst))
}

async function powerPointBatch(jobs: PdfJob[], outputFolder: string): Promise<boolean> {
    if (!isWindows || !jobs.length) return false
    const listPath = path.join(outputFolder, "ijosin-soc-list.json")
    fs.writeFileSync(listPath, JSON.stringify(jobs), "utf8")
    const script = `$list = Get-Content -Raw -Encoding UTF8 $env:PPT_LIST | ConvertFrom-Json; $ppt = New-Object -ComObject PowerPoint.Application; try { $ppt.DisplayAlerts = 1; foreach ($j in @($list)) { try { $doc = $ppt.Presentations.Open([IO.Path]::GetFullPath($j.src), -1, 0, 0); $doc.SaveAs([IO.Path]::GetFullPath($j.dst), 32); $doc.Close() } catch {} } } finally { $ppt.Quit(); [Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null }`
    try {
        await execFileAsync("powershell.exe", ["-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script], { timeout: 30 * 60 * 1000, env: { ...process.env, PPT_LIST: listPath } })
    } catch (err) {
        // PowerPoint not available or failed
    }
    try {
        fs.unlinkSync(listPath)
    } catch {
        // ignore
    }
    return jobs.some((j) => fs.existsSync(j.dst))
}

export async function presentationsToPdf(files: string[], onBatch: (pdfs: string[]) => Promise<void> | void): Promise<number> {
    if (!files.length) return 0
    const outputFolder = getDataFolderPath("imports", "SOC")
    const jobs: PdfJob[] = files.map((f) => ({ src: f, dst: path.join(outputFolder, path.basename(f, path.extname(f)) + ".pdf") }))
    sendToMain(ToMain.ALERT, `Preparing ${files.length} SOC hymn${files.length === 1 ? "" : "s"}. A big folder can take a while, so please keep Ijosin Deck open. Each hymn appears under Songs of the Church when it's ready.`)

    let noLibreOffice = false
    let ready = 0
    let done = 0
    for (let i = 0; i < jobs.length; i += 20) {
        const chunk = jobs.slice(i, i + 20)
        let todo = chunk.filter((j) => !fs.existsSync(j.dst))
        if (todo.length && !noLibreOffice) {
            const ok = await libreOfficeBatch(todo, outputFolder)
            if (!ok && !todo.some((j) => fs.existsSync(j.dst))) noLibreOffice = true
        }
        todo = chunk.filter((j) => !fs.existsSync(j.dst))
        if (todo.length) await powerPointBatch(todo, outputFolder)

        const pdfs = chunk.filter((j) => fs.existsSync(j.dst)).map((j) => j.dst)
        done += chunk.length
        ready += pdfs.length
        if (pdfs.length) await onBatch(pdfs)
        if (i === 0 && !pdfs.length) {
            sendToMain(ToMain.ALERT, "Ijosin Deck couldn't open these PowerPoint files. To bring them in, this computer needs Microsoft PowerPoint or the free LibreOffice. If one of them is installed, please open a file in it once, close it, and try again.")
            return 0
        }
        if (jobs.length > 20) sendToMain(ToMain.TOAST, `SOC hymns ready: ${done} of ${jobs.length}`)
    }
    if (ready < jobs.length) sendToMain(ToMain.TOAST, `${ready} of ${jobs.length} SOC files came in. ${jobs.length - ready} couldn't be opened.`)
    return ready
}
''')
rm = "src/electron/IPC/responsesMain.ts"
edit(rm, """        if (slides.length) await importShow("powerpoint", slides)
        return
    }
""", """        if (slides.length) await presentationsToPdf(slides, (pdfs) => importShow("pdf", pdfs))
        return
    }
    if (data.channel === "soc_powerpoint") {
        const pptFiles: string[] = await selectFilesDialog("", data.format)
        if (pptFiles.length) await presentationsToPdf(pptFiles, (pdfs) => importShow("pdf", pdfs))
        return
    }
""")
edit(rm, 'import { pptToPdf } from "../output/ppt/pptToPdf"', 'import { presentationsToPdf, pptToPdf } from "../output/ppt/pptToPdf"')
w = "src/frontend/components/main/popups/IjosinWelcome.svelte"
edit(w, """    function importSocPowerPoint() {
        markSocImport()
        sendMain(Main.IMPORT, { channel: "powerpoint", format: { name: "PowerPoint", extensions: ["ppt", "pptx", "pptm"] } })""", """    function importSocPowerPoint() {
        markSocImport(120)
        sendMain(Main.IMPORT, { channel: "soc_powerpoint", format: { name: "PowerPoint", extensions: ["ppt", "pptx", "pptm"] } })""")
imp = "src/frontend/components/main/popups/Import.svelte"
edit(imp, """on:click={() => {
                markSocImport()
                pptText()
            }}>""", """on:click={() => {
                markSocImport(120)
                sendMain(Main.IMPORT, { channel: "soc_powerpoint", format: { name: "PowerPoint", extensions: ["ppt", "pptx", "pptm"] } })
                activePopup.set(null)
            }}>""")

# 24b. SOC titles: drop a trailing "-fsoc" (and "-fsoc-1(1)") that some SOC file packs add
edit("src/frontend/ijosin/songbook.ts", 'const title = (match[3] || "").replace(/[_]+/g, " ").trim()', 'const title = (match[3] || "").replace(/[_]+/g, " ").replace(/[\\s-]*f?soc(?:[\\s-]*\\d+)?(?:\\s*\\(\\d+\\))?\\s*$/i, "").trim()')
# 25. Read SOC .ppt files directly (no PowerPoint or LibreOffice needed): sheet-music pictures in slide order,
#     with the hymn title and number from the slide text; anything it can't read goes to the PDF route of step 24
import shutil
here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(root, "src/electron/ijosin"), exist_ok=True)
shutil.copy(os.path.join(here, "files", "socPpt.ts"), os.path.join(root, "src/electron/ijosin/socPpt.ts"))
shutil.copy(os.path.join(here, "files", "socPptShow.ts"), os.path.join(root, "src/frontend/ijosin/socPptShow.ts"))
rm = "src/electron/IPC/responsesMain.ts"
edit(rm, """        if (slides.length) await presentationsToPdf(slides, (pdfs) => importShow("pdf", pdfs))
        return
    }
    if (data.channel === "soc_powerpoint") {
        const pptFiles: string[] = await selectFilesDialog("", data.format)
        if (pptFiles.length) await presentationsToPdf(pptFiles, (pdfs) => importShow("pdf", pdfs))
        return
    }
""", """        if (slides.length) await importSocPresentations(slides)
        return
    }
    if (data.channel === "soc_powerpoint") {
        const pptFiles: string[] = await selectFilesDialog("", data.format)
        if (pptFiles.length) await importSocPresentations(pptFiles)
        return
    }
""")
edit(rm, """// Ijosin: every SOC PDF and PowerPoint in a folder, including folders inside it
""", """// Ijosin: SOC PowerPoint files. Old .ppt files are read directly; the rest go through PDF (PowerPoint or LibreOffice)
async function importSocPresentations(files: string[]) {
    const others: string[] = []
    let batch: { name: string; content: string }[] = []
    let read = 0
    const pptFiles = files.filter((f) => /\\.ppt$/i.test(f))
    if (pptFiles.length > 20) sendToMain(ToMain.ALERT, `Bringing in ${pptFiles.length} SOC hymns. Each one appears under Songs of the Church when it's ready.`)
    for (const file of files) {
        if (!/\\.ppt$/i.test(file)) {
            others.push(file)
            continue
        }
        let hymn: SocPptHymn | null = null
        try {
            hymn = readSocPpt(file)
        } catch (err) {
            hymn = null
        }
        if (!hymn) {
            others.push(file)
            continue
        }
        batch.push({ name: hymn.name, content: JSON.stringify(hymn) })
        read++
        if (batch.length >= 25) {
            sendToMain(ToMain.IMPORT2, { channel: "soc_ppt", data: batch })
            batch = []
            await new Promise((r) => setTimeout(r, 300))
            if (pptFiles.length > 50) sendToMain(ToMain.TOAST, `SOC hymns ready: ${read} of ${pptFiles.length}`)
        }
    }
    if (batch.length) sendToMain(ToMain.IMPORT2, { channel: "soc_ppt", data: batch })
    if (others.length) await presentationsToPdf(others, (pdfs) => importShow("pdf", pdfs))
}

// Ijosin: every SOC PDF and PowerPoint in a folder, including folders inside it
""")
edit(rm, 'import { presentationsToPdf, pptToPdf } from "../output/ppt/pptToPdf"', 'import { presentationsToPdf, pptToPdf } from "../output/ppt/pptToPdf"\nimport { readSocPpt, type SocPptHymn } from "../ijosin/socPpt"')
fr = "src/frontend/IPC/responsesMain.ts"
edit(fr, 'import { convertPowerpoint } from "../converters/powerpoint/powerpointImporter"', 'import { convertPowerpoint } from "../converters/powerpoint/powerpointImporter"\nimport { convertSocPpt } from "../ijosin/socPptShow"')
edit(fr, "            powerpoint: () => convertPowerpoint(data),", "            powerpoint: () => convertPowerpoint(data),\n            soc_ppt: () => convertSocPpt(data as { name?: string; content: string }[]),")
# hymn numbers like "595b"
sb = "src/frontend/ijosin/songbook.ts"
edit(sb, "0*(\\d{1,4})(?!\\d)", "0*(\\d{1,4}(?:[a-d](?![a-z]))?)(?!\\d)")
edit(sb, """    const number = String(Number(match[2]))
    if (!number || number === "0" || Number(number) > 1500) return null""", """    const digits = match[2].replace(/[a-d]$/i, "")
    const number = String(Number(digits)) + match[2].slice(digits.length).toLowerCase()
    if (!Number(digits) || Number(digits) > 1500) return null""")

# 26. Hymn pictures sit inside each slide instead of in the slide background, so a Bible verse or anything else
#     shown after a hymn replaces it on the screen (a background stays up when the next thing has none);
#     hymns brought in before this are fixed as they open
shutil.copy(os.path.join(here, "files", "hymnMedia.ts"), os.path.join(root, "src/frontend/ijosin/hymnMedia.ts"))
ims = "src/frontend/converters/imageShow.ts"
edit(ims, 'import { applySongbookNumber } from "../ijosin/songbook"', 'import { applySongbookNumber } from "../ijosin/songbook"\nimport { hymnPictureItem } from "../ijosin/hymnMedia"')
edit(ims, """            notes: "",
            items: []
        }

        const backgroundId = uid()
        backgrounds.push([backgroundId, path])

        const layoutData = { background: backgroundId, mediaTransition: { type: "none", duration: 0, easing: "linear" } as const }
""", """            notes: "",
            items: [hymnPictureItem(path) as any]
        }

        const layoutData = {}
""")
ih = "src/frontend/converters/importHelpers.ts"
edit(ih, """    if (!show.media) show.media = {}

    // remove unused children slides""", """    if (!show.media) show.media = {}
    moveHymnBackgroundsIntoSlides(show)

    // remove unused children slides""")
edit(ih, 'import { get } from "svelte/store"', 'import { get } from "svelte/store"\nimport { moveHymnBackgroundsIntoSlides } from "../ijosin/hymnMedia"')

print("Rebrand applied")
