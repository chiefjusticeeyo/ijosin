import { execFile } from "child_process"
import fs from "fs"
import path from "path"
import { promisify } from "util"
import { isMac, isWindows } from "../.."
import { ToMain } from "../../../types/IPC/ToMain"
import { sendToMain } from "../../IPC/main"
import { openURL } from "../../IPC/responsesMain"
import { getDataFolderPath, sanitizeFileName, selectFilesDialog } from "../../utils/files"

export async function pptToPdf() {
    const files = await selectFilesDialog("", { name: "PowerPoint", extensions: ["ppt", "pptx", "pptm"] }, false)
    if (!files.length) return

    const pptPath = files[0]
    const outputFolder = getDataFolderPath("imports", "PowerPoint")
    const safeName = sanitizeFileName(path.basename(pptPath, path.extname(pptPath)))
    const pdfPath = path.join(outputFolder, `${safeName}.pdf`)

    processPptToPdf(pptPath, pdfPath, outputFolder)
}

async function processPptToPdf(inputPath: string, outputPath: string, outputFolder: string) {
    if (!fs.existsSync(inputPath) || !fs.lstatSync(inputPath).isFile()) {
        sendToMain(ToMain.TOAST, "Input file does not exist or is a directory")
        return
    }

    sendToMain(ToMain.ALERT, "popup.importing")

    // 1. Try LibreOffice first
    if (await convertWithLibreOffice(inputPath, outputPath, outputFolder)) {
        sendToMain(ToMain.IMPORT2, { channel: "pdf", data: [outputPath] })
        return
    }

    // 2. Try PowerPoint if LibreOffice is not installed or failed
    if (await convertWithPowerPoint(inputPath, outputPath)) {
        sendToMain(ToMain.IMPORT2, { channel: "pdf", data: [outputPath] })
        return
    }

    // 3. Both failed or not installed -> Alert user and open LibreOffice download link
    sendToMain(ToMain.ALERT, isWindows ? "LibreOffice or PowerPoint is not installed or not found in default location.<br>Upon LibreOffice installation, it's recommended to enable the 'Add to PATH' option." : isMac ? "LibreOffice or PowerPoint is not installed or not found" : "LibreOffice is not installed or not found")
    setTimeout(() => openURL("https://www.libreoffice.org/download/"), 500)
}

// SHELL

const execFileAsync = promisify(execFile)

const DEFAULT_SOFFICE_PATHS: Record<string, string[]> = {
    win32: [path.join(process.env.PROGRAMFILES || "C:\\Program Files", "LibreOffice", "program", "soffice.exe"), path.join(process.env["PROGRAMFILES(X86)"] || "C:\\Program Files (x86)", "LibreOffice", "program", "soffice.exe")],
    darwin: ["/Applications/LibreOffice.app/Contents/MacOS/soffice"],
    linux: ["/usr/bin/soffice", "/usr/bin/libreoffice"]
}

function getSofficePath(): string {
    const paths = DEFAULT_SOFFICE_PATHS[process.platform] || []
    return paths.find((p) => fs.existsSync(p)) || "soffice"
}

async function convertWithLibreOffice(inputPath: string, outputPath: string, outputFolder: string): Promise<boolean> {
    try {
        const sofficePath = getSofficePath()
        await execFileAsync(sofficePath, ["--headless", "--convert-to", "pdf", "--outdir", outputFolder, inputPath], { timeout: 120000 })
        return fs.existsSync(outputPath)
    } catch (err) {
        return false
    }
}

async function convertWithPowerPoint(inputPath: string, outputPath: string): Promise<boolean> {
    if (!isWindows && !isMac) return false

    try {
        if (isWindows) {
            const script = `$in = $env:PPT_IN; $out = $env:PPT_OUT; $ppt = New-Object -ComObject PowerPoint.Application; try { $ppt.DisplayAlerts = 1; $doc = $ppt.Presentations.Open([IO.Path]::GetFullPath($in), -1, 0, 0); $doc.SaveAs([IO.Path]::GetFullPath($out), 32); $doc.Close() } finally { $ppt.Quit(); [Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null }`
            await execFileAsync("powershell.exe", ["-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script], { timeout: 60000, env: { ...process.env, PPT_IN: inputPath, PPT_OUT: outputPath } })
        } else if (isMac) {
            const script = `tell application "Microsoft PowerPoint"\nset theDoc to open (POSIX file "${inputPath.replace(/"/g, '\\"')}")\nsave theDoc in (POSIX file "${outputPath.replace(/"/g, '\\"')}") as save as PDF\nclose theDoc saving no\nend tell`
            await execFileAsync("osascript", ["-e", script], { timeout: 60000 })
        }
    } catch (err) {
        // PowerPoint not available or failed
    }
    return fs.existsSync(outputPath)
}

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
