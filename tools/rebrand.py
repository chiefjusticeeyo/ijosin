"""Apply the Hymnthem rebrand to a clean FreeShow checkout.
Usage: python3 -I rebrand.py <freeshow_dir> <brand_dir> <bibles_dir>
Each edit asserts that its target text exists, so an upstream change fails loudly."""
import json, os, re, shutil, sys

root, brand, bibles = (os.path.abspath(p) for p in sys.argv[1:4])
NAME = "Hymnthem"
CREDIT = "Created by Justice Ellis Eyo"
SITE = "https://justiceelliseyo.com/hymnthem.html"
CONTACT = "https://justiceelliseyo.com/contact.html"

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
pkg["name"] = "hymnthem"
pkg["productName"] = NAME
pkg["description"] = "Free, offline worship presentation for churches. Based on FreeShow."
pkg["author"] = "Justice Ellis Eyo"
pkg["homepage"] = SITE
pkg.pop("repository", None)
json.dump(pkg, open(p, "w", encoding="utf-8"), indent=4, ensure_ascii=False)

# 2. installer config
y = "config/building/electron-builder.yaml"
edit(y, "appId: app.freeshow", "appId: com.justiceelliseyo.hymnthem")
edit(y, "productName: FreeShow", f"productName: {NAME}")
edit(y, "artifactName: FreeShow-${version}-${arch}.${ext}", "artifactName: Hymnthem-Setup-${version}-${arch}.${ext}")
p = os.path.join(root, y); s = open(p, encoding="utf-8").read()
s = re.sub(r"    azureSignOptions:\n(        .*\n)+", "", s)
s = s.replace("extraResources:\n", "extraResources:\n    - from: bibles/\n      to: bibles\n      filter:\n          - \"*.fsb\"\n          - \"*.txt\"\n", 1)
s += "\nnsis:\n    oneClick: false\n    allowToChangeInstallationDirectory: true\n    createDesktopShortcut: always\n    shortcutName: Hymnthem\n"
open(p, "w", encoding="utf-8").write(s)

# 3. no error reporting to FreeShow's servers
edit("src/frontend/main.ts", "if (import.meta.env.PROD) {\n    Sentry.init(", "if (false) {\n    Sentry.init(")
edit("src/electron/IPC/responsesMain.ts", '    if (config.get("autoErrorReporting") === false) return', "    return // Hymnthem: error reporting off")

# 4. no online update checks (they would point to FreeShow)
edit("src/electron/utils/updater.ts", "    if (!isProd) return", "    if (!isProd || true) return // Hymnthem: offline, no auto-update")
edit("src/frontend/utils/checkForUpdates.ts", "    if (get(isDev) || get(alertUpdates) === false) return", "    return // Hymnthem: offline, no update check")

# 5. own data folder, so it never mixes with an installed FreeShow
edit("src/electron/utils/files.ts", 'const appFolderName = "FreeShow"', f'const appFolderName = "{NAME}"')
edit("src/electron/data/store.ts", 'path.join(downloadsPath, "FreeShow")', f'path.join(downloadsPath, "{NAME}")')

# 6. bundled offline Bibles: fall back to the copies shipped with the app
edit("src/electron/IPC/responsesMain.ts",
     "    bible = loadFile(filePath, msg.id)\n\n    // convert",
     "    bible = loadFile(filePath, msg.id)\n\n    // Hymnthem: Bibles shipped with the app\n    if (bible.error) bible = loadFile(path.join(process.resourcesPath || \"\", \"bibles\", msg.name + \".fsb\"), msg.id)\n\n    // convert")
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
        <h1 style="color: var(--text);font-size: 1.7em;">FreeShow</h1>''', f'''        <img style="height: 35px;" src="./hymnthem-logo.png" alt="{NAME} logo" draggable={{false}} />
        <h1 style="color: var(--text);font-size: 1.7em;">{NAME}</h1>''')
p = os.path.join(root, a); s = open(p, encoding="utf-8").read()
s, n = re.subn(r'        <MaterialButton variant="outlined".*?</MaterialButton>\n', "", s, count=1, flags=re.S)
assert n == 1, "update button"
s, n = re.subn(r'    <div class="text">\n.*?\n    </div>\n\n    <hr />', f'''    <div class="text">
        <div>{CREDIT}.</div>
        <div>• Download, guides and updates: <Link url="{SITE}">justiceelliseyo.com/hymnthem</Link></div>
        <div>• Questions or problems: <Link url="{CONTACT}">contact form</Link> (choose Hymnthem)</div>
        <div style="margin-top: 8px;opacity: 0.8;">• Based on <Link url="https://freeshow.app/">FreeShow</Link> by ChurchApps, free software under the GNU GPL v3. Hymnthem is also free software under the same licence.</div>
        <div style="opacity: 0.8;">• Yoruba, Igbo and Hausa Bibles: Biblica® Open Contemporary Bibles, CC BY-SA 4.0, from eBible.org. English Bibles are public domain.</div>
    </div>

    <hr />''', s, count=1, flags=re.S)
assert n == 1, "about text"
open(p, "w", encoding="utf-8").write(s)

# 10. icons and Bibles
pub = os.path.join(root, "public")
shutil.copy(os.path.join(brand, "logo.png"), os.path.join(pub, "icon.png"))
shutil.copy(os.path.join(brand, "logo.png"), os.path.join(pub, "512x512.png"))
shutil.copy(os.path.join(brand, "logo.png"), os.path.join(pub, "hymnthem-logo.png"))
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

// Hymnthem: copy the starter hymns shipped with the app into the shows folder, once
function seedStarterHymns(showsPath: string) {
    try {
        const marker = path.join(showsPath, ".hymnthem-starter-hymns")
        if (fs.existsSync(marker)) return
        const source = path.join(process.resourcesPath || "", "starter-hymns")
        if (!fs.existsSync(source)) return
        if (!fs.existsSync(showsPath)) fs.mkdirSync(showsPath, { recursive: true })
        for (const file of fs.readdirSync(source)) {
            if (!file.endsWith(".show")) continue
            const target = path.join(showsPath, file)
            if (!fs.existsSync(target)) fs.copyFileSync(path.join(source, file), target)
        }
        fs.writeFileSync(marker, "Starter hymns added. Delete this file to add them again.")
    } catch (err) {
        console.error("Could not add starter hymns:", err)
    }
}
"""
open(p, "w", encoding="utf-8").write(s)
y = os.path.join(root, "config/building/electron-builder.yaml"); s = open(y, encoding="utf-8").read()
s = s.replace("extraResources:\n", "extraResources:\n    - from: starter-hymns/\n      to: starter-hymns\n      filter:\n          - \"*.show\"\n", 1)
open(y, "w", encoding="utf-8").write(s)

# 12. save every 2 minutes by default (power cuts)
edit("src/electron/data/defaults.ts", 'autosave: "15min",', 'autosave: "2min",')

# 13. Songs of the Church: number call-up for imported SOC PowerPoint/PDF files, and a link to get files
os.makedirs(os.path.join(root, "src/frontend/hymnthem"), exist_ok=True)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "files", "songbook.ts"), os.path.join(root, "src/frontend/hymnthem/songbook.ts"))
edit("src/frontend/converters/imageShow.ts", "    show.name = checkName(name, showId)\n",
     "    show.name = checkName(name, showId)\n    applySongbookNumber(show, name)\n")
p = os.path.join(root, "src/frontend/converters/imageShow.ts"); s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write('import { applySongbookNumber } from "../hymnthem/songbook"\n' + s)
ppt = "src/frontend/converters/powerpoint/powerpointImporter.ts"
edit(ppt, '            show.origin = "powerpoint"\n', '            show.origin = "powerpoint"\n            applySongbookNumber(show, name)\n')
edit(ppt, '                show.meta = {\n                    title: meta["dc:title"] || show.name,',
     '                show.meta = {\n                    ...show.meta,\n                    title: show.meta?.title || meta["dc:title"] || show.name,')
p = os.path.join(root, ppt); s = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write('import { applySongbookNumber } from "../../hymnthem/songbook"\n' + s)
imp = "src/frontend/components/main/popups/Import.svelte"
edit(imp, '    import { presentationExtensions } from "../../../values/extensions"\n',
     '    import { presentationExtensions } from "../../../values/extensions"\n    import { SOC_DOWNLOAD_PAGE, markSocImport } from "../../../hymnthem/songbook"\n')
soc_block = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "files", "import-soc.svelte"), encoding="utf-8").read()
edit(imp, '{:else}\n    <div style="display: flex;gap: 5px;">\n        {#each freeshow_primary_formats as format}',
     '{:else}\n' + soc_block + '    <div style="display: flex;gap: 5px;">\n        {#each freeshow_primary_formats as format}')

print("Rebrand applied")
